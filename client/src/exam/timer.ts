/** 125 -> "02:05" */
export function formatTime(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}

/**
 * Counts down from `remainingSeconds`, which the server computed from its own clock.
 * This is only a display: the server decides when the attempt really ends.
 * Using performance.now() (not Date.now()) means changing the computer's clock cannot cheat the display.
 */
export function startCountdown(
  remainingSeconds: number,
  onTick: (secondsLeft: number) => void,
  onExpire: () => void,
): void {
  const endsAt = performance.now() + remainingSeconds * 1000;
  let expired = false;

  const tick = () => {
    const left = Math.max(0, Math.round((endsAt - performance.now()) / 1000));
    onTick(left);
    if (left === 0 && !expired) {
      expired = true;
      onExpire();
    }
  };

  tick();
  setInterval(tick, 500);
}
