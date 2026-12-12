(function () {
  "use strict";
  if (typeof document !== "undefined") document.documentElement.classList.add("js-ready");

  function validateBookmark(bookmark, contract) {
    const fail = (message) => ({ ok: false, unlock: false, message: `UNVERIFIED recovery data: ${message}` });
    if (!bookmark || typeof bookmark !== "object" || Array.isArray(bookmark)) return fail("The bookmark is not a JSON object. Keep the current console state and recover from the original task records.");
    const required = ["task_id", "operator_id", "operator_version", "format_version", "reported_current_stage", "references"];
    const missing = required.filter((key) => !(key in bookmark));
    if (missing.length) return fail(`Missing required fields: ${missing.join(", ")}. Keep the current console state and use a complete bookmark or the original task records.`);
    if (bookmark.task_id !== contract.taskId) return fail("The task identity does not match. Keep the current console state and choose the bookmark for this task.");
    if (bookmark.operator_id !== contract.operatorId) return fail("The operator identity does not match. Keep the current console state and choose this operator's bookmark.");
    if (bookmark.operator_version !== contract.operatorVersion) return fail("The operator version does not match. Keep the current console state and recover against the exact operator version.");
    if (bookmark.format_version !== contract.formatVersion) return fail("The bookmark format version does not match. Keep the current console state and use the original task records for recovery.");
    if (!contract.allowedStageIds.includes(bookmark.reported_current_stage)) return fail("The reported stage does not belong to this console. Keep the current console state and recover from the accepted design.");
    if (!Array.isArray(bookmark.references)) return fail("The references field must be a list. Keep the current console state and use a complete bookmark.");
    const stageReferences = contract.referencesByStage && contract.referencesByStage[bookmark.reported_current_stage];
    if (!Array.isArray(stageReferences)) return fail("This console has no complete reference registry for the reported stage. Keep the current console state and recover from original accepted records.");
    const allowed = new Set(contract.allowedReferences.map((item) => `${item.id}\u0000${item.version}`));
    const expected = new Map(stageReferences.map((item) => [`${item.id}\u0000${item.version}`, item.receipt_locator]));
    if (bookmark.references.length !== expected.size) return fail("The current-stage reference set is incomplete or has extra entries. Keep the current console state and recover from exact accepted records.");
    const seen = new Set();
    for (const item of bookmark.references) {
      if (!item || typeof item !== "object" || typeof item.id !== "string" || typeof item.version !== "string" || typeof item.receipt_locator !== "string") return fail("A reference is missing its identity, version, or receipt locator. Keep the current console state and use a complete bookmark.");
      const key = `${item.id}\u0000${item.version}`;
      if (seen.has(key)) return fail("The bookmark repeats a current-stage reference. Keep the current console state and use the exact exported set.");
      seen.add(key);
      if (!allowed.has(key) || !expected.has(key)) return fail("A referenced handoff identity or version is not part of the reported current stage. Keep the current console state and recover from accepted records.");
      if (expected.get(key) !== item.receipt_locator) return fail("A reference receipt locator does not match this current stage. Keep the current console state and recover from exact accepted records.");
    }
    return {
      ok: true,
      unlock: false,
      message: "UNVERIFIED recovery data: identities match this console. The task orchestrator must revalidate the exact handoffs, original authority, validation evidence, dependencies, and actual receipts before readiness can be restored. This import changed no prompt, permission, receipt, approval, or stage lock."
    };
  }

  function decodeContract(encoded) {
    const bytes = Uint8Array.from(atob(encoded), (character) => character.charCodeAt(0));
    return JSON.parse(new TextDecoder().decode(bytes));
  }

  function initBookmark(root) {
    const contract = decodeContract(root.dataset.bookmarkContract);
    const exportButton = root.querySelector("#export-bookmark");
    const importButton = root.querySelector("#import-bookmark");
    const importFile = root.querySelector("#bookmark-file");
    const output = root.querySelector("#bookmark-result");
    const bookmarkText = root.querySelector("#bookmark-json");
    if (!exportButton || !importButton || !importFile || !output || !bookmarkText) return;
    exportButton.addEventListener("click", () => {
      const bookmark = {
        task_id: contract.taskId,
        operator_id: contract.operatorId,
        operator_version: contract.operatorVersion,
        format_version: contract.formatVersion,
        reported_current_stage: contract.currentStageId,
        references: contract.currentReferences
      };
      const blob = new Blob([JSON.stringify(bookmark, null, 2) + "\n"], { type: "application/json" });
      bookmarkText.value = JSON.stringify(bookmark, null, 2) + "\n";
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = `${contract.taskId}-${contract.operatorId}-workflow-state-bookmark.json`;
      link.click();
      URL.revokeObjectURL(link.href);
      output.textContent = "Bookmark download requested. The JSON remains visible below for manual copy and save; no download success is claimed.";
    });
    importButton.addEventListener("click", async () => {
      const file = importFile.files && importFile.files[0];
      if (!file) {
        output.textContent = "UNVERIFIED recovery data: choose a JSON bookmark first. The current console state is unchanged.";
        return;
      }
      try {
        const result = validateBookmark(JSON.parse(await file.text()), contract);
        output.textContent = result.message;
      } catch (_error) {
        output.textContent = "UNVERIFIED recovery data: the selected file is not valid JSON. The current console state is unchanged; choose a complete bookmark or recover from original task records.";
      }
    });
  }

  const api = { validateBookmark };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof globalThis !== "undefined") globalThis.PromptMakerPages = api;
  if (typeof document !== "undefined") {
    document.addEventListener("DOMContentLoaded", () => {
      const bookmark = document.querySelector("#bookmark-root");
      if (bookmark) initBookmark(bookmark);
    });
  }
})();
