const $ = (id) => document.getElementById(id);
const fileInput = $("audioFile");
const dropZone = $("dropZone");
const generateBtn = $("generateBtn");
let selectedFile = null;

async function refreshStatus() {
  try {
    const r = await fetch("/api/status");
    const s = await r.json();
    $("statusText").textContent = s.message;
    $("statusDot").classList.toggle("ready", s.ready);
  } catch {
    $("statusText").textContent = "Server status unavailable";
  }
}
refreshStatus();

function updateButton() {
  generateBtn.disabled = !(selectedFile && $("generatedText").value.trim() && $("consent").checked);
}
function setFile(file) {
  if (!file) return;
  selectedFile = file;
  $("fileName").textContent = file.name;
  $("fileHint").textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB · ready`;
  updateButton();
}
fileInput.addEventListener("change", () => setFile(fileInput.files[0]));
["dragenter","dragover"].forEach(evt => dropZone.addEventListener(evt, e => {e.preventDefault();dropZone.classList.add("drag")}));
["dragleave","drop"].forEach(evt => dropZone.addEventListener(evt, e => {e.preventDefault();dropZone.classList.remove("drag")}));
dropZone.addEventListener("drop", e => setFile(e.dataTransfer.files[0]));
$("generatedText").addEventListener("input", e => {
  $("counter").textContent = `${e.target.value.length.toLocaleString()} / 5,000`;
  updateButton();
});
$("consent").addEventListener("change", updateButton);

generateBtn.addEventListener("click", async () => {
  $("error").classList.add("hidden");
  $("result").classList.add("hidden");
  generateBtn.disabled = true;
  generateBtn.querySelector("span").textContent = "Generating…";
  const form = new FormData();
  form.append("reference_audio", selectedFile);
  form.append("reference_text", $("referenceText").value);
  form.append("generated_text", $("generatedText").value);
  form.append("consent", "true");
  try {
    const response = await fetch("/api/generate", {method:"POST", body:form});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Generation failed.");
    $("audioPlayer").src = data.audio_url;
    $("downloadLink").href = data.audio_url;
    $("demoNote").classList.toggle("hidden", !data.demo_mode);
    $("result").classList.remove("hidden");
    $("result").scrollIntoView({behavior:"smooth",block:"nearest"});
  } catch (err) {
    $("error").textContent = err.message;
    $("error").classList.remove("hidden");
  } finally {
    generateBtn.querySelector("span").textContent = "Generate speech";
    updateButton();
  }
});
