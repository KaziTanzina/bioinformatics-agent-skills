"""Serve the scientific research assistant on the local Mac."""

import argparse
from email import policy
from email.parser import BytesParser
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit

from scripts.assess import ROOT, assess
from scripts.assistant_tables import summarize_evidence, uploaded_data


ASSETS = Path(__file__).with_name("assistant_web")
EXAMPLES = {
    "single-cell": "Single-cell heterogeneity",
    "paired": "Paired design and confounding",
    "baseline": "Biological baseline",
    "indeterminate": "Population claim (indeterminate)",
    "multiomics": "Multi-omics alignment",
    "provenance": "Sequence provenance",
    "microbiome": "Microbiome taxonomy",
    "survival": "Survival model validation",
}
CLAIMS = {
    "equal_observed_within_patient_fractions": "Equal observed patient fractions",
    "largest_state_cell_contributor": "Named patient contributes the most state cells",
    "contrast_estimable": "Paired contrast is estimable",
    "candidate_lowers_brier": "Candidate lowers Brier loss",
    "all_expected_assays_aligned": "Observed assays exactly match the expected manifest",
    "no_metadata_disagreements": "Identical sequence groups have no metadata disagreements",
    "all_taxonomy_calls_match": "All eligible taxonomy calls match at every supplied rank",
    "survival_split_disjoint": "Survival train and test patient IDs are disjoint",
    "survival_candidate_lowers_brier": "Candidate lowers fixed-horizon survival Brier loss",
    "other": "Other claim",
}
VERDICTS = {
    "supported_on_supplied_data": "Supported on supplied data",
    "unsupported_on_supplied_data": "Unsupported on supplied data",
    "abstain": "Abstained",
}
MAX_BODY = 1_000_000


def pretty(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)


def fields_for(example):
    fields = {"question": "", "statement": "", "kind": "", "patient": "", "data": "", "contrast": ""}
    if example:
        source = json.loads((ROOT / "examples/v0.4" / f"{'single-cell' if example == 'indeterminate' else example}.json").read_text(encoding="utf-8"))
        fields.update(question=source["question"], statement=source["claim"]["statement"],
                      kind=source["claim"]["kind"], data=pretty(source["data"]))
        if example == "indeterminate":
            fields.update(
                question="Does this single-cell state have the same prevalence across all patients?",
                statement="The observed fractions establish equal underlying prevalence in the population.",
                kind="other",
            )
    return fields


def run_assessment(fields):
    claim = {"kind": fields["kind"], "statement": fields["statement"]}
    if fields["kind"] == "largest_state_cell_contributor":
        claim["patient"] = fields["patient"]
    return assess({"question": fields["question"], "claim": claim,
                   "data": json.loads(fields["data"])}, include_packet=True)


def render_list(items):
    return "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in items) + "</ul>"


def render_table(headers, rows):
    if not rows:
        return ""
    heading = "".join(f'<th scope="col">{escape(name)}</th>' for name in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in row) + "</tr>"
                   for row in rows)
    return (f'<div class="table-wrap"><table><thead><tr>{heading}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def render_chart(chart):
    if chart is None or not chart[2]:
        return ""
    caption, maximum, bars = chart
    lines = []
    for label, value, formatted in bars:
        meter = (f'<meter min="0" max="{maximum}" value="{value}" aria-label="{escape(label)}"></meter>'
                 if value is not None else '')
        lines.append(f'<div class="chart-row"><span>{escape(label)}</span>{meter}'
                     f'<strong>{escape(formatted)}</strong></div>')
    return f'<figure><figcaption>{escape(caption)}</figcaption>{"".join(lines)}</figure>'


def report_text(result, verdict, interpretation, headers, rows, reasons):
    lines = [
        "Scientific assessment", "", "Research question", result["question"], "",
        "Free-text claim (not independently verified)", result["claim"]["statement"], "",
        f"Structured claim type: {result['claim']['kind']}", f"Verdict: {verdict}",
        result["verdict_scope"], f"Selected skill: {result['selection']['skill'] or 'None'}",
        "Selection: " + "; ".join(reasons),
        f"Computational check: {result['execution'].get('utility', 'Not run')}",
        "", "Computed findings and interpretation", interpretation,
    ]
    if rows:
        lines.extend(" · ".join(f"{name}: {value}" for name, value in zip(headers, row)) for row in rows)
    if result.get("input_source"):
        lines += ["Input columns: " + ", ".join(result["input_source"]["columns"])]
    if result["unsupported_claims"]:
        lines += ["", "Claims not established by this check"]
        lines.extend(item["reason"] for item in result["unsupported_claims"])
    lines += ["", "Scientific limitations"]
    lines.extend(result["limitations"] or ["No skill-specific assessment was possible."])
    return "\n".join(lines) + "\n"


def render_result(result):
    if not result:
        return '<div class="empty"><h2>Assessment</h2><p>Run a check to see the verdict and computed evidence here.</p></div>'
    route = result["selection"]
    reasons = [f"{name}: {', '.join(cues)}" for name, cues in route["matching_rules"].items()]
    reasons = reasons or ["No routing cues matched."]
    execution = result["execution"]
    interpretation, headers, rows, chart = summarize_evidence(result)
    verdict = "Indeterminate" if result["verdict"] == "abstain" else VERDICTS[result["verdict"]]
    packet = result.get("reasoning_packet")
    packet_html = ""
    if packet:
        packet_html = (
            '<details><summary>LLM reasoning packet</summary>'
            '<p>Review before copying into an external model. This packet was prepared locally.</p>'
            '<label for="packet">Packet JSON</label>'
            f'<textarea id="packet" readonly rows="8">{escape(pretty(packet))}</textarea>'
            '<button id="copy-packet" class="secondary" type="button">Copy packet</button>'
            '<span id="copy-status" role="status"></span></details>'
        )
    reason_html = f'<p>{escape(result["reason"].capitalize())}.</p>' if "reason" in result else ""
    unsupported = [item["reason"] for item in result["unsupported_claims"]]
    source = result.get("input_source")
    source_html = f'<p>Validated upload columns: {escape(", ".join(source["columns"]))}</p>' if source else ""
    report = report_text(result, verdict, interpretation, headers, rows, reasons)
    utility = execution.get("utility")
    return (
        '<div class="result-header"><h2>Assessment</h2>'
        '<button class="secondary" id="export-text" type="button">Download report</button></div>'
        f'<p class="verdict {result["verdict"]}">{verdict}</p>'
        f'{reason_html}<p class="scope">{escape(result["verdict_scope"])}</p>'
        '<h3>Unverified free-text claim</h3>'
        f'<p>{escape(result["claim"]["statement"])}</p>'
        '<h3>Skill selection</h3>'
        f'<p><strong>{escape(route["skill"] or "No single skill selected")}</strong></p>'
        f'{render_list(reasons)}'
        '<h3>Computed findings</h3>'
        f'{source_html}{render_table(headers, rows)}{render_chart(chart)}'
        '<h3>Scientific interpretation</h3>'
        f'<p>{escape(interpretation)}</p>'
        '<h3>Scientific limitations</h3>'
        + (render_list(result["limitations"]) if result["limitations"] else '<p>No skill-specific assessment was possible.</p>')
        + (f'<h3>Claims not established by this check</h3>{render_list(unsupported)}' if unsupported else '')
        + '<details><summary>Technical details · raw JSON</summary>'
        + (f'<p>Executed utility: <code>{escape(utility)}</code></p>' if utility else '')
        + f'<pre id="report-json">{escape(pretty(result))}</pre>'
        + '<button class="secondary" id="export-report" type="button">Export JSON</button></details>'
        + packet_html
        + f'<textarea id="report-text" hidden>{escape(report)}</textarea>'
    )


def read_form(headers, body):
    content_type = headers.get_content_type()
    if content_type == "application/x-www-form-urlencoded":
        form = parse_qs(body.decode("utf-8"), keep_blank_values=True, max_num_fields=6)
        return {key: values[0] for key, values in form.items()}, None
    if content_type != "multipart/form-data":
        raise ValueError("Submit the assessment form.")
    message = BytesParser(policy=policy.default).parsebytes(
        f'Content-Type: {headers["Content-Type"]}\r\n\r\n'.encode("ascii") + body
    )
    if not message.is_multipart() or message.defects:
        raise ValueError("Invalid form upload.")
    fields, upload = {}, None
    for part in message.iter_parts():
        name = part.get_param("name", header="content-disposition")
        filename = part.get_filename()
        value = part.get_payload(decode=True)
        if value is None or part.defects:
            raise ValueError("Invalid form field encoding.")
        if name == "upload" and filename:
            if upload:
                raise ValueError("Choose one table file.")
            upload = filename, value
        elif name in fields_for("") and filename is None:
            fields[name] = value.decode("utf-8")
    return fields, upload


def render_page(fields, result=None, error=None):
    options = ['<option value="" disabled>Choose a structured claim</option>']
    for key, label in CLAIMS.items():
        selected = " selected" if fields["kind"] == key else ""
        options.append(f'<option value="{key}"{selected}>{label}</option>')
    values = {name: escape(value) for name, value in fields.items()}
    values.update(
        examples="".join(f'<a href="/?example={key}">{label}</a>' for key, label in EXAMPLES.items()),
        claim_options="".join(options),
        error=f'<p class="error" role="alert">{escape(error)}</p>' if error else "",
        result=render_result(result),
    )
    template = Template((ASSETS / "index.html").read_text(encoding="utf-8"))
    return template.substitute(values).encode("utf-8")


class AssistantHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_content(self, status, body, content_type="text/html; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self'; form-action 'self'; "
                         "base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def local_request(self):
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        host = self.headers.get("Host")
        origin = self.headers.get("Origin")
        if host not in hosts or (origin is not None and origin != f"http://{host}"):
            self.send_content(403, b"Use the local assistant address.", "text/plain; charset=utf-8")
            return False
        return True

    def do_GET(self):
        if not self.local_request():
            return
        url = urlsplit(self.path)
        static = {"/style.css": "text/css", "/app.js": "text/javascript"}
        if url.path in static:
            self.send_content(200, (ASSETS / url.path[1:]).read_bytes(), static[url.path] + "; charset=utf-8")
        elif url.path == "/":
            example = parse_qs(url.query).get("example", [""])[0]
            if example and example not in EXAMPLES:
                self.send_content(404, b"Unknown example.", "text/plain; charset=utf-8")
            else:
                self.send_content(200, render_page(fields_for(example)))
        else:
            self.send_content(404, b"Not found.", "text/plain; charset=utf-8")

    def do_POST(self):
        if not self.local_request():
            return
        if self.path != "/assess":
            self.send_content(404, b"Not found.", "text/plain; charset=utf-8")
            return
        fields = fields_for("")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise ValueError("Submit a form smaller than 1 MB.")
            form, upload = read_form(self.headers, self.rfile.read(length))
            fields.update({name: form[name] for name in fields if name in form})
            if upload:
                data, headers = uploaded_data(fields["question"], *upload, fields["contrast"])
                fields["data"] = pretty(data)
            result = run_assessment(fields)
            if upload:
                source = {"format": Path(upload[0]).suffix.lower()[1:], "columns": headers}
                result["input_source"] = source
                if "reasoning_packet" in result:
                    result["reasoning_packet"]["assessment"]["input_source"] = source
            body = render_page(fields, result)
        except (ValueError, TypeError, KeyError, ZeroDivisionError, OverflowError, RecursionError) as error:
            self.send_content(400, render_page(fields, error=f"Check the form. {error}"))
        else:
            self.send_content(200, body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    try:
        with HTTPServer(("127.0.0.1", args.port), AssistantHandler) as server:
            print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, OverflowError, OSError) as error:
        parser.exit(1, f"research assistant: {error}\n")


if __name__ == "__main__":
    main()
