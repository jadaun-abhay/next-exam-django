// Entry point for the exam-taking page (attempts/attempt.html). It wires three things together:
// the countdown display, autosaving answers, and submitting the form.
import { Autosaver } from "./autosave";
import { formatTime, startCountdown } from "./timer";
import type { ExamConfig, SaveResult } from "./types";

/** querySelector that fails loudly if the template and this script ever disagree. */
function required<T extends Element>(root: ParentNode, selector: string): T {
  const element = root.querySelector<T>(selector);
  if (!element) throw new Error(`Missing element: ${selector}`);
  return element;
}

const form = required<HTMLFormElement>(document, "#exam");
const timer = required<HTMLElement>(document, "#timer");
const status = required<HTMLElement>(document, "#save-state");

const config: ExamConfig = {
  answerUrl: form.dataset.answerUrl ?? "",
  remainingSeconds: Number(form.dataset.remaining),
  csrfToken: required<HTMLInputElement>(form, "[name=csrfmiddlewaretoken]").value,
};

const messages: Record<SaveResult, string> = {
  saved: "Saved",
  closed: "",
  rejected: "Could not save that answer",
  failed: "Not saved - check your connection",
};

const autosaver = new Autosaver(config, (result) => {
  if (result === "closed") {
    location.reload(); // the server has ended the attempt; show the result page
    return;
  }
  status.textContent = messages[result];
});

// Any click on an option inside a question's <fieldset> schedules a save of that question.
form.addEventListener("change", (event) => {
  const fieldset = (event.target as HTMLElement).closest("fieldset");
  if (fieldset) {
    status.textContent = "Saving...";
    autosaver.schedule(fieldset);
  }
});

// Submitting (by button or by the timer) first flushes unsaved answers, then really submits.
let submitting = false;
async function submit(): Promise<void> {
  if (submitting) return;
  submitting = true;
  await autosaver.flush();
  form.submit();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  void submit();
});

startCountdown(
  config.remainingSeconds,
  (left) => {
    timer.textContent = formatTime(left);
    timer.classList.toggle("text-bad-ink", left <= 60);
  },
  () => void submit(),
);
