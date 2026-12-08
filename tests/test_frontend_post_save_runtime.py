import json
import subprocess
from pathlib import Path


APP_JS = (Path(__file__).parents[1] / "app.js").read_text(encoding="utf-8")


def _run_handler(fetch_behavior, expected):
    start = APP_JS.index("async function confirmAiSchedulesGreen")
    end = APP_JS.index("const aiExtractButton", start)
    handler = APP_JS[start:end]
    script = f"""
const handler = {json.dumps(handler)};
const confirmAiSchedulesGreen = new Function(`
  let aiSaveInProgress = false;
  let aiRequiresConfirmation = true;
  let aiDrafts = [{{artist:'PLAVE', title:'Show', date:'2026-12-24', time:'20:00', category:'comeback'}}];
  const textarea = {{value:'original announcement'}};
  const button = {{disabled:false}};
  const status = {{textContent:''}};
  const document = {{getElementById: id => id === 'aiAnnouncement' ? textarea : button}};
  const $ = selector => selector === '#aiAnnouncement' ? textarea : selector === '#aiConfirmBtn' ? button : status;
  const aiApiUrl = path => path;
  const setAiStatus = value => {{ status.textContent = value; }};
  const renderAiPreview = () => {{}};
  const mergeBackendEvents = () => {{}};
  const refreshAiMetrics = async () => {{}};
  const aiJson = async response => {{
    if (!response.ok) {{ const error = new Error('save failed'); error.status = response.status; throw error; }}
    return response.body || {{}};
  }};
  const fetch = async (...args) => ({json.dumps(fetch_behavior)});
  {handler}
  return {{confirmAiSchedulesGreen, textarea, button, status, getDrafts: () => aiDrafts}};
`)();
confirmAiSchedulesGreen.confirmAiSchedulesGreen().then(() => {{
  const result = {{textarea: confirmAiSchedulesGreen.textarea.value, button: confirmAiSchedulesGreen.button.disabled, drafts: confirmAiSchedulesGreen.getDrafts().length}};
  const expected = {json.dumps(expected)};
  if (JSON.stringify(result) !== JSON.stringify(expected)) {{
    console.error('runtime state mismatch', JSON.stringify({{expected, actual: result}}));
    process.exit(1);
  }}
}});
"""
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr or result.stdout


def test_successful_save_clears_textarea_and_disables_confirmation():
    _run_handler(
        {"ok": True, "status": 200, "body": {"schedule": {"artist": "PLAVE"}}},
        {"textarea": "", "button": True, "drafts": 0},
    )


def test_failed_save_preserves_textarea_and_unsaved_draft():
    _run_handler(
        {"ok": False, "status": 500, "body": {}},
        {"textarea": "original announcement", "button": False, "drafts": 1},
    )
