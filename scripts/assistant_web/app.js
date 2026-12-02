"use strict";

const claim = document.querySelector("#kind");
const patientField = document.querySelector("#patient-field");
const patient = document.querySelector("#patient");

function updatePatientField() {
  const needsPatient = claim.value === "largest_state_cell_contributor";
  patientField.hidden = !needsPatient;
  patient.required = needsPatient;
}
claim.addEventListener("change", updatePatientField);
updatePatientField();

const upload = document.querySelector("#upload");
const contrastField = document.querySelector("#contrast-field");
function updateUpload() {
  contrastField.hidden = upload.files.length === 0;
}
upload.addEventListener("change", updateUpload);
updateUpload();

function download(text, filename, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

document.querySelector("#export-report")?.addEventListener("click", () => {
  download(document.querySelector("#report-json").textContent + "\n",
    "scientific-assessment.json", "application/json");
});
document.querySelector("#export-text")?.addEventListener("click", () => {
  download(document.querySelector("#report-text").value,
    "scientific-assessment.txt", "text/plain;charset=utf-8");
});

document.querySelector("#copy-packet")?.addEventListener("click", async () => {
  const packet = document.querySelector("#packet");
  const status = document.querySelector("#copy-status");
  try {
    await navigator.clipboard.writeText(packet.value);
    status.textContent = "Copied";
  } catch {
    packet.select();
    status.textContent = "Selected. Press ⌘C to copy.";
  }
});
