// script.js
let pages = [];
let currentUtterance = null;
let currentPageIndex = 0;
let isPaused = false;

document.getElementById("uploadBtn").addEventListener("click", uploadPdf);
document.getElementById("playBtn").addEventListener("click", playFromCurrent);
document.getElementById("pauseBtn").addEventListener("click", pauseSpeech);
document.getElementById("resumeBtn").addEventListener("click", resumeSpeech);
document.getElementById("stopBtn").addEventListener("click", stopSpeech);

function uploadPdf() {
  const input = document.getElementById("pdfInput");
  if (!input.files.length) {
    alert("Please select a PDF file first.");
    return;
  }
  const fd = new FormData();
  fd.append("pdf", input.files[0]);

  document.getElementById("status").innerText = "Parsing PDF...";

  fetch("/upload", { method: "POST", body: fd })
    .then(res => res.json())
    .then(data => {
      if (data.error) {
        document.getElementById("status").innerText = "Error: " + data.error;
        return;
      }
      pages = data.pages || [];
      renderPages();
      document.getElementById("status").innerText = `Loaded ${pages.length} pages: ${data.filename}`;
      // if keyword provided, jump to first matching page
      const kw = document.getElementById("keyword").value.trim();
      if (kw) {
        const idx = findPageWithKeyword(kw);
        if (idx !== -1) {
          currentPageIndex = idx;
          scrollToPage(idx);
        } else {
          document.getElementById("status").innerText += " — keyword not found";
        }
      } else {
        currentPageIndex = 0;
      }
    })
    .catch(err => {
      document.getElementById("status").innerText = "Upload failed";
      console.error(err);
    });
}

function renderPages() {
  const container = document.getElementById("pages");
  container.innerHTML = "";
  pages.forEach((p, i) => {
    const card = document.createElement("div");
    card.className = "page-card";
    card.id = "page-" + i;

    const header = document.createElement("div");
    header.className = "page-header";
    const title = document.createElement("h3");
    title.innerText = `Page ${i + 1}`;
    const jump = document.createElement("button");
    jump.className = "btn";
    jump.innerText = "Jump & Read";
    jump.onclick = () => {
      currentPageIndex = i;
      playFromCurrent();
      scrollToPage(i);
    };
    header.appendChild(title);
    header.appendChild(jump);

    const text = document.createElement("div");
    text.className = "page-text";
    text.innerText = p || "[No selectable text on this page]";

    card.appendChild(header);
    card.appendChild(text);
    container.appendChild(card);
  });
}

function findPageWithKeyword(kw) {
  kw = kw.toLowerCase();
  for (let i = 0; i < pages.length; i++) {
    if ((pages[i] || "").toLowerCase().includes(kw)) return i;
  }
  return -1;
}

function scrollToPage(i) {
  const el = document.getElementById("page-" + i);
  if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
}

function speak(text, onEnd) {
  stopSpeech(); // stop existing
  if (!("speechSynthesis" in window)) {
    alert("Your browser does not support speechSynthesis.");
    return;
  }
  const ut = new SpeechSynthesisUtterance(text);
  ut.rate = 1; // speed
  ut.pitch = 1;
  // choose voice if available
  const voices = window.speechSynthesis.getVoices();
  if (voices.length) {
    ut.voice = voices[0];
  }
  ut.onend = () => {
    currentUtterance = null;
    if (typeof onEnd === "function") onEnd();
  };
  currentUtterance = ut;
  window.speechSynthesis.speak(ut);
}

function playFromCurrent() {
  if (!pages.length) { alert("No PDF loaded."); return; }
  const kw = document.getElementById("keyword").value.trim();
  if (kw) {
    const idx = findPageWithKeyword(kw);
    if (idx !== -1) currentPageIndex = idx;
  }
  speakPageSequence(currentPageIndex);
}

function speakPageSequence(start) {
  if (start >= pages.length) {
    document.getElementById("status").innerText = "Finished reading all pages.";
    return;
  }
  const pageText = pages[start] || "";
  document.getElementById("status").innerText = `Reading page ${start + 1}...`;
  scrollToPage(start);
  speak(pageText, () => {
    // after finishing page, move to next
    if (!isPaused) {
      currentPageIndex = start + 1;
      speakPageSequence(currentPageIndex);
    } else {
      document.getElementById("status").innerText = "Paused";
    }
  });
}

function pauseSpeech() {
  if (window.speechSynthesis.speaking) {
    window.speechSynthesis.pause();
    isPaused = true;
    document.getElementById("status").innerText = "Paused";
  }
}

function resumeSpeech() {
  if (isPaused) {
    window.speechSynthesis.resume();
    isPaused = false;
    document.getElementById("status").innerText = `Resuming page ${currentPageIndex + 1}...`;
  }
}

function stopSpeech() {
  window.speechSynthesis.cancel();
  currentUtterance = null;
  isPaused = false;
  document.getElementById("status").innerText = "Stopped";
}
