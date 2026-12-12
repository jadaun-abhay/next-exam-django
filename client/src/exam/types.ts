/** What the server told us about this attempt, read from data-* attributes on the <form id="exam">. */
export interface ExamConfig {
  answerUrl: string;
  remainingSeconds: number;
  csrfToken: string;
}

/**
 * Outcome of one autosave request.
 *  saved    - the server stored the answer
 *  closed   - the server says the attempt is over (deadline passed or already submitted)
 *  rejected - the answer was invalid; retrying will not help
 *  failed   - network problem; the answer is not saved yet
 */
export type SaveResult = "saved" | "closed" | "rejected" | "failed";
