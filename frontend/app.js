const BACKEND_BASE = "http://127.0.0.1:8000/api/v1";
let portalLinks = [];
const portalList = document.getElementById("portal-list");
const portalFeedback = document.getElementById("portal-feedback");
const portalNoteInput = document.getElementById("portal-note");
const portalApiKeyInput = document.getElementById("portal-api-key");
const fileHashEl = document.getElementById("file-hash");
const uploadForm = document.getElementById("upload-form");
const extractForm = document.getElementById("extract-form");
const uploadResult = document.getElementById("upload-result");
const extractResult = document.getElementById("extract-result");
const fileInput = document.getElementById("doc-file");

function renderPortals() {
  portalList.innerHTML = "";
  portalLinks.forEach((portal) => {
    const card = document.createElement("div");
    card.className = "portal-card";
    card.innerHTML = `
      <div>
        <strong>${portal.name}</strong>
        <p>${portal.description}</p>
      </div>
      <button type="button">Open</button>
    `;

    card.querySelector("button").addEventListener("click", async () => {
      portalFeedback.textContent = "";
      const confirmRedirect = confirm(
        `You are about to open ${portal.name}. Do you want to continue?`
      );
      if (!confirmRedirect) {
        portalFeedback.textContent = "Portal redirect canceled by user.";
        return;
      }

      const userNote = portalNoteInput.value.trim();
      const apiKey = portalApiKeyInput.value.trim();

      try {
        const response = await fetch(`${BACKEND_BASE}/portals/confirm`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            portal_id: portal.id,
            permission_given: true,
            user_note: userNote || undefined,
            api_key: apiKey || undefined,
          }),
        });

        const data = await response.json();
        if (!response.ok) {
          portalFeedback.textContent = `Portal confirmation failed: ${data.detail || response.statusText}`;
          return;
        }

        portalFeedback.textContent = data.message;
        window.open(data.redirect_url, "_blank");
      } catch (error) {
        portalFeedback.textContent = `Error confirming portal: ${error.message}`;
      }
    });

    portalList.appendChild(card);
  });
}

async function loadPortals() {
  try {
    const response = await fetch(`${BACKEND_BASE}/portals`);
    const data = await response.json();
    if (!response.ok) {
      portalFeedback.textContent = `Unable to load portals: ${data.detail || response.statusText}`;
      return;
    }
    portalLinks = data;
    renderPortals();
  } catch (error) {
    portalFeedback.textContent = `Unable to load portals: ${error.message}`;
  }
}

async function computeSHA256(file) {
  const buffer = await file.arrayBuffer();
  const hashBuffer = await crypto.subtle.digest("SHA-256", buffer);
  const hashArray = Array.from(new Uint8Array(hashBuffer));
  return hashArray.map((b) => b.toString(16).padStart(2, "0")).join("");
}

fileInput.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) {
    fileHashEl.textContent = "No file selected";
    return;
  }
  fileHashEl.textContent = "Computing hash...";
  const hash = await computeSHA256(file);
  fileHashEl.textContent = hash;
});

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = document.getElementById("doc-title").value.trim();
  const source = document.getElementById("doc-source").value.trim();
  const file = fileInput.files[0];
  if (!file) {
    uploadResult.textContent = "Please select a file before uploading.";
    return;
  }
  const confirmUpload = confirm(
    "Upload the selected document and create a secure hashed record?"
  );
  if (!confirmUpload) {
    uploadResult.textContent = "Upload canceled by user.";
    return;
  }

  const content = await file.text();
  try {
    const response = await fetch(`${BACKEND_BASE}/documents`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        title,
        source,
        content,
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      uploadResult.textContent = `Upload failed: ${data.detail || response.statusText}`;
      return;
    }

    uploadResult.textContent = `Uploaded successfully. Document ID: ${data.id}, SHA-256: ${fileHashEl.textContent}`;
  } catch (error) {
    uploadResult.textContent = `Upload error: ${error.message}`;
  }
});

extractForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const documentId = document.getElementById("extract-doc-id").value.trim();
  const text = document.getElementById("extract-text").value.trim();
  let schema;

  try {
    schema = JSON.parse(document.getElementById("extract-schema").value.trim());
  } catch (err) {
    extractResult.textContent = "Schema must be valid JSON.";
    return;
  }

  if (!documentId || !text) {
    extractResult.textContent = "Document ID and text are required.";
    return;
  }

  const confirmExtract = confirm(
    "Run structured extraction on this text? You will be prompted before every step."
  );
  if (!confirmExtract) {
    extractResult.textContent = "Extraction canceled by user.";
    return;
  }

  try {
    const response = await fetch(`${BACKEND_BASE}/extract`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        document_id: documentId,
        source: "frontend-demo",
        text,
        schema,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      extractResult.textContent = `Extraction failed: ${data.detail || response.statusText}`;
      return;
    }
    extractResult.textContent = JSON.stringify(data, null, 2);
  } catch (error) {
    extractResult.textContent = `Extraction error: ${error.message}`;
  }
});

loadPortals();
