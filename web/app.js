import { removeGeminiWatermark, preloadAlphaMaps } from "./gemini-unwatermark.js";

const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("file-input");
const browseBtn = document.getElementById("browse-btn");
const sampleBtn = document.getElementById("sample-btn");
const resultSection = document.getElementById("result-section");
const statusBadge = document.getElementById("status-badge");
const formatSelect = document.getElementById("format-select");
const downloadBtn = document.getElementById("download-btn");
const resetBtn = document.getElementById("reset-btn");
const imgBefore = document.getElementById("img-before");
const imgAfter = document.getElementById("img-after");
const beforeClip = document.getElementById("before-clip");
const compareDivider = document.getElementById("compare-divider");
const compareSlider = document.getElementById("compare-slider");
const statsEl = document.getElementById("stats");

let currentFileName = "image";
let currentCleanedCanvas = null;

preloadAlphaMaps().catch(() => {});

function updateSlider(val) {
  beforeClip.style.clipPath = `inset(0 ${100 - val}% 0 0)`;
  compareDivider.style.left = `${val}%`;
}

compareSlider.addEventListener("input", (e) => {
  updateSlider(Number(e.target.value));
});

browseBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  fileInput.click();
});

dropzone.addEventListener("click", () => fileInput.click());

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  const file = e.dataTransfer?.files?.[0];
  if (file && file.type.startsWith("image/")) {
    processFile(file);
  }
});

fileInput.addEventListener("change", () => {
  const file = fileInput.files?.[0];
  if (file) processFile(file);
});

window.addEventListener("paste", (e) => {
  const items = e.clipboardData?.items || [];
  for (const item of items) {
    if (item.type.startsWith("image/")) {
      const file = item.getAsFile();
      if (file) processFile(file);
      break;
    }
  }
});

sampleBtn.addEventListener("click", async (e) => {
  e.stopPropagation();
  sampleBtn.disabled = true;
  try {
    const res = await fetch("../assets/before_clean.png");
    const blob = await res.blob();
    const file = new File([blob], "before_clean.png", { type: blob.type || "image/png" });
    await processFile(file);
  } finally {
    sampleBtn.disabled = false;
  }
});

resetBtn.addEventListener("click", () => {
  resultSection.classList.add("hidden");
  dropzone.classList.remove("hidden");
  fileInput.value = "";
  currentCleanedCanvas = null;
  downloadBtn.disabled = true;
});

downloadBtn.addEventListener("click", () => {
  if (!currentCleanedCanvas) return;
  const mime = formatSelect.value;
  const ext = mime === "image/jpeg" ? "jpg" : mime === "image/webp" ? "webp" : "png";
  const quality = mime === "image/png" ? undefined : 0.95;
  currentCleanedCanvas.toBlob(
    (blob) => {
      if (!blob) return;
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${currentFileName}_clean.${ext}`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    },
    mime,
    quality
  );
});

function loadImage(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = url;
  });
}

async function processFile(file) {
  currentFileName = file.name.replace(/\.[^.]+$/, "") || "image";
  dropzone.classList.add("hidden");
  resultSection.classList.remove("hidden");
  statusBadge.className = "badge";
  statusBadge.textContent = "Processing...";
  downloadBtn.disabled = true;
  statsEl.innerHTML = "";

  const srcUrl = URL.createObjectURL(file);
  try {
    const img = await loadImage(srcUrl);
    const canvas = document.createElement("canvas");
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(img, 0, 0);

    const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const { imageData: cleanedData, changed, elapsedMs, info } = await removeGeminiWatermark(imageData);

    const outCanvas = document.createElement("canvas");
    outCanvas.width = cleanedData.width;
    outCanvas.height = cleanedData.height;
    outCanvas.getContext("2d").putImageData(cleanedData, 0, 0);
    currentCleanedCanvas = outCanvas;

    imgBefore.src = srcUrl;
    imgAfter.src = outCanvas.toDataURL("image/png");
    compareSlider.value = "50";
    updateSlider(50);

    if (changed) {
      statusBadge.className = "badge found";
      statusBadge.textContent = `Watermark removed (${info.name})`;
      statsEl.innerHTML = [
        `<span class="stat-chip">Size: ${info.width}×${info.height}</span>`,
        `<span class="stat-chip">Position: (${info.x}, ${info.y})</span>`,
        `<span class="stat-chip">Score: ${info.score}</span>`,
        `<span class="stat-chip">Gain: ${info.gain}</span>`,
        `<span class="stat-chip">Time: ${elapsedMs} ms</span>`,
      ].join("");
    } else {
      statusBadge.className = "badge none";
      statusBadge.textContent = "No watermark detected (unchanged)";
      statsEl.innerHTML = [
        `<span class="stat-chip">Size: ${info.width}×${info.height}</span>`,
        `<span class="stat-chip">Score: ${info.score}</span>`,
        `<span class="stat-chip">Time: ${elapsedMs} ms</span>`,
      ].join("");
    }

    downloadBtn.disabled = false;
  } catch (err) {
    statusBadge.className = "badge none";
    statusBadge.textContent = "Failed to process image";
    statsEl.textContent = String(err);
  }
}
