import type { ExamConfig, SaveResult } from "./types";

const RETRIES = 3;
const RETRY_DELAY_MS = 1500;
const DEBOUNCE_MS = 300;

const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

/** POST one answer to Django's `attempts:answer` view and translate the HTTP status. */
async function postAnswer(config: ExamConfig, questionId: string, optionIds: string[]): Promise<SaveResult> {
  // Django's AnswerForm reads normal form fields, so send form-encoded data (not JSON).
  const body = new URLSearchParams({ question_id: questionId });
  optionIds.forEach((id) => body.append("option_id", id));

  for (let attempt = 0; attempt < RETRIES; attempt++) {
    try {
      const response = await fetch(config.answerUrl, {
        method: "POST",
        headers: { "X-CSRFToken": config.csrfToken }, // Django rejects POSTs without this
        body,
      });
      if (response.ok) return "saved";
      if (response.status === 409) return "closed";
      if (response.status === 400) return "rejected";
    } catch {
      // Network blip: fall through and retry.
    }
    await sleep(RETRY_DELAY_MS);
  }
  return "failed";
}

/** Reads which options are ticked inside one question's <fieldset>. */
function checkedOptionIds(fieldset: HTMLFieldSetElement): string[] {
  return Array.from(fieldset.querySelectorAll<HTMLInputElement>("input:checked")).map((input) => input.value);
}

/**
 * Saves a question shortly after the student stops clicking.
 * Each question has its own timer, so quick clicks on one question send a single request.
 */
export class Autosaver {
  private pending = new Map<HTMLFieldSetElement, number>();

  constructor(
    private config: ExamConfig,
    private onResult: (result: SaveResult) => void,
  ) {}

  schedule(fieldset: HTMLFieldSetElement): void {
    window.clearTimeout(this.pending.get(fieldset));
    this.pending.set(
      fieldset,
      window.setTimeout(() => {
        this.pending.delete(fieldset);
        void this.save(fieldset);
      }, DEBOUNCE_MS),
    );
  }

  /** Save everything still waiting, e.g. just before submitting. */
  async flush(): Promise<void> {
    const waiting = Array.from(this.pending.keys());
    waiting.forEach((fieldset) => window.clearTimeout(this.pending.get(fieldset)));
    this.pending.clear();
    await Promise.all(waiting.map((fieldset) => this.save(fieldset)));
  }

  private async save(fieldset: HTMLFieldSetElement): Promise<void> {
    const questionId = fieldset.dataset.question;
    if (!questionId) return;
    this.onResult(await postAnswer(this.config, questionId, checkedOptionIds(fieldset)));
  }
}
