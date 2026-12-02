from http.client import HTTPResponse
from io import BytesIO
import json
import re
from types import SimpleNamespace
from html import unescape
import unittest
from urllib.parse import urlencode

from scripts.research_assistant import AssistantHandler, fields_for
from scripts.assess import assess


class MemoryConnection:
    """Carry HTTP bytes through the request handler without opening a port."""

    def __init__(self, request):
        self.input = BytesIO(request)
        self.output = BytesIO()

    def makefile(self, mode, *args):
        return self.input

    def sendall(self, data):
        self.output.write(data)


class AssistantHttpTests(unittest.TestCase):
    def request(self, path, fields=None, host="127.0.0.1:8000", upload=None):
        method = "POST" if fields is not None else "GET"
        headers = f"{method} {path} HTTP/1.0\r\nHost: {host}\r\n"
        body = urlencode(fields).encode("ascii") if fields is not None else b""
        content_type = "application/x-www-form-urlencoded"
        if upload:
            content_type = "multipart/form-data; boundary=table-boundary"
            chunks = [
                f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode() + value.encode()
                for key, value in fields.items()
            ]
            filename, content = upload
            chunks.append(f'Content-Disposition: form-data; name="upload"; filename="{filename}"'
                          f'\r\nContent-Type: text/plain\r\n\r\n'.encode() + content)
            body = (b"--table-boundary\r\n" + b"\r\n--table-boundary\r\n".join(chunks)
                    + b"\r\n--table-boundary--\r\n")
        if fields is not None:
            headers += f"Content-Type: {content_type}\r\nContent-Length: {len(body)}\r\n"
        conn = MemoryConnection(headers.encode("ascii") + b"\r\n" + body)
        AssistantHandler(conn, ("127.0.0.1", 0), SimpleNamespace(server_port=8000))
        response = HTTPResponse(SimpleNamespace(makefile=lambda *args: BytesIO(conn.output.getvalue())))
        response.begin()
        return response.status, response.read().decode("utf-8")

    def test_each_example_runs_and_renders_the_actual_assessment(self):
        expected = {
            "single-cell": ("supported_on_supplied_data", "single-cell-heterogeneity"),
            "paired": ("unsupported_on_supplied_data", "paired-accessibility"),
            "baseline": ("unsupported_on_supplied_data", "bcr-prediction-validation"),
        }
        for name, (verdict, skill) in expected.items():
            with self.subTest(example=name):
                status, page = self.request(f"/?example={name}")
                fields = fields_for(name)
                self.assertEqual(status, 200)
                self.assertIn(fields["question"], page)
                status, page = self.request("/assess", fields)
                self.assertEqual(status, 200)
                report = self.embedded_json(page, "report-json")
                packet = self.embedded_json(page, "packet")
                self.assertEqual(report["verdict"], verdict)
                self.assertEqual(report["selection"]["skill"], skill)
                self.assertIn("Computed findings", page)
                backend = assess({
                    "question": fields["question"],
                    "claim": {"kind": fields["kind"], "statement": fields["statement"]},
                    "data": json.loads(fields["data"]),
                }, include_packet=True)
                self.assertEqual(report, backend)
                self.assertEqual(packet, report["reasoning_packet"])

    def test_invalid_json_keeps_form_and_explains_error(self):
        fields = fields_for("paired")
        fields["data"] = "{broken"
        status, page = self.request("/assess", fields)
        self.assertEqual(status, 400)
        self.assertIn('role="alert"', page)
        self.assertIn("{broken", page)
        self.assertNotIn('id="export-report"', page)

    def test_ambiguous_route_reports_abstention(self):
        fields = fields_for("single-cell")
        fields["question"] = "Does the patient single-cell state differ in a paired batch contrast?"
        status, page = self.request("/assess", fields)
        self.assertEqual(status, 200)
        self.assertIn("No single skill selected", page)
        self.assertIn("No computational check ran.", page)
        self.assertNotIn('id="packet"', page)

    def test_user_text_is_escaped(self):
        fields = fields_for("baseline")
        fields["statement"] = '</textarea><script>alert("test")</script>'
        status, page = self.request("/assess", fields)
        self.assertEqual(status, 200)
        self.assertNotIn("<script>alert", page)
        self.assertEqual(self.embedded_json(page, "report-json")["claim"]["statement"],
                         fields["statement"])

    def test_local_host_and_static_routes(self):
        self.assertEqual(self.request("/", host="elsewhere.example:8000")[0], 403)
        self.assertEqual(self.request("/?example=unknown")[0], 404)
        self.assertEqual(self.request("/app.js")[0], 200)
        self.assertEqual(self.request("/style.css")[0], 200)

    def test_csv_upload_renders_computed_tables_chart_and_text_report(self):
        fields = fields_for("single-cell")
        fields["data"] = "{ignored while upload is selected"
        upload = ("cells.csv", b"patient,eligible,selected\nP1,200,80\nP2,25,10\nP3,25,10\n")
        status, page = self.request("/assess", fields, upload=upload)
        self.assertEqual(status, 200)
        self.assertIn("Validated upload columns: patient, eligible, selected", page)
        self.assertIn('<th scope="col">Within-patient fraction</th>', page)
        self.assertIn('<meter min="0" max="1" value="0.8"', page)
        self.assertIn("Technical details · raw JSON", page)
        self.assertIn("Unverified free-text claim", page)
        self.assertIn('id="export-text"', page)
        self.assertIn("Scientific assessment", page)
        report = self.embedded_json(page, "report-json")
        self.assertEqual(report["input_source"]["format"], "csv")
        self.assertEqual(report["execution"]["evidence"]["P1"]["within_patient_fraction"], 0.4)

    def test_tsv_baseline_upload_maps_columns_by_name(self):
        fields = fields_for("baseline")
        upload = ("predictions.tsv", b"candidate\toutcome\tparticipant\tbaseline\tobservation\n"
                  b"1\t1\tP1\t0.75\tO1\n0\t0\tP1\t0.25\tO2\n"
                  b"1\t1\tP1\t0.75\tO3\n0.5\t0\tP2\t0.25\tO1\n")
        status, page = self.request("/assess", fields, upload=upload)
        self.assertEqual(status, 200)
        report = self.embedded_json(page, "report-json")
        self.assertEqual(report["execution"]["evidence"]["candidate_brier"], 0.125)
        self.assertIn("The candidate has higher loss on the supplied records.", page)

    def test_paired_upload_uses_explicit_header_order(self):
        fields = fields_for("paired")
        upload = ("design.csv", b"intercept,patient_P2,follow_up,batch_B\n"
                  b"1,0,0,0\n1,0,1,1\n1,1,0,0\n1,1,1,1\n")
        fields["contrast"] = "[0,0,1,0]"
        status, page = self.request("/assess", fields, upload=upload)
        self.assertEqual(status, 200)
        self.assertIn("The supplied design has rank 3 of 4.", page)
        self.assertIn('<meter min="0" max="4" value="3"', page)
        fields["contrast"] = "[0,1]"
        status, page = self.request("/assess", fields, upload=upload)
        self.assertEqual(status, 400)
        self.assertIn("one contrast coefficient per design column", page)

    def test_upload_rejects_missing_duplicate_and_ragged_columns(self):
        fields = fields_for("single-cell")
        for content, message in (
            (b"patient,eligible\nP1,2\n", "Missing: selected."),
            (b"patient,eligible,eligible\nP1,2,1\n", "unique, nonblank column names"),
            (b"patient,eligible,selected\nP1,2\n", "one nonblank value per column"),
            (b"patient,eligible,selected\nP1,two,1\n", "Invalid numeric value"),
        ):
            with self.subTest(content=content):
                status, page = self.request("/assess", fields, upload=("counts.csv", content))
                self.assertEqual(status, 400)
                self.assertIn(message, page)

    def test_indeterminate_demo_can_show_evidence_without_validating_prose(self):
        status, page = self.request("/?example=indeterminate")
        self.assertEqual(status, 200)
        self.assertIn("underlying prevalence", page)
        status, page = self.request("/assess", fields_for("indeterminate"))
        self.assertEqual(status, 200)
        self.assertIn(">Indeterminate</p>", page)
        report = self.embedded_json(page, "report-json")
        self.assertEqual(report["verdict"], "abstain")
        self.assertEqual(report["execution"]["status"], "executed")

    def test_extended_json_examples_render_evidence_charts_and_packets(self):
        expected = {
            "multiomics": ("multiomics-design", "Specimen mismatch"),
            "provenance": ("sequence-provenance", "Distinct normalized strings"),
            "microbiome": ("microbiome-taxonomy-validation", "Both unresolved"),
            "survival": ("survival-model-validation", "Clinical baseline Brier loss"),
        }
        for example, (skill, label) in expected.items():
            with self.subTest(example=example):
                status, page = self.request(f"/?example={example}")
                self.assertEqual(status, 200)
                self.assertIn(fields_for(example)["question"], page)
                status, page = self.request("/assess", fields_for(example))
                self.assertEqual(status, 200)
                self.assertIn(label, page)
                self.assertIn("<meter ", page)
                report = self.embedded_json(page, "report-json")
                self.assertEqual(report["selection"]["skill"], skill)
                self.assertEqual(report["reasoning_packet"]["status"], "prepared_not_executed")

    def test_nested_workflow_rejects_flat_upload(self):
        status, page = self.request("/assess", fields_for("survival"),
                                    upload=("outcomes.csv", b"patient,time,event\nP1,12,0\n"))
        self.assertEqual(status, 400)
        self.assertIn("This workflow uses structured JSON", page)

    @staticmethod
    def embedded_json(page, identifier):
        value = re.search(rf'<(textarea|pre) id="{identifier}"[^>]*>(.*?)</\1>', page, re.S)
        return json.loads(unescape(value[2]))
