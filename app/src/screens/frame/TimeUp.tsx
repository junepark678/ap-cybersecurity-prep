import { t } from '../../text/catalogue';
import { ExamFrame } from './ExamFrame';
import type { FrameModel } from './model';
import './Timer.css';

/** The frame as it stood at 0:00: red digits, no notice, nothing hidden (UI-TIMER-20, DEC-24). */
export function endedFrame(model: FrameModel): FrameModel {
  return { ...model, timer: model.timer && { remainingSeconds: 0, hidden: false, warning: true, noticeOpen: false } };
}

/** The sentence the hand-off shows and the shell announces: "Time is up. Section I has ended." */
export const timeUpMessage = (model: FrameModel) => t('timeUp', { section: model.title });

/**
 * The brief hand-off at 0:00 (#82, UI-TIMER-20). The engine has already ended the section by itself; for
 * `TIME_UP_MS` the student sees the ended frame at 0:00 under a short message, and nothing on it can be operated:
 * the frame is inert, so no press, key or focus reaches it. Then the shell draws whatever phase the engine moved to
 * (the break after Section I, completion after Section II). The message is spoken by the shell's live region, so
 * the card here is hidden from assistive technology to avoid saying it twice.
 */
export function TimeUp({ model }: { model: FrameModel }) {
  return <div class="TimeUp" data-section={model.section}>
    <div class="TimeUp__frame" aria-hidden="true" ref={element => { element?.setAttribute('inert', ''); }}>
      <ExamFrame model={endedFrame(model)} onCommand={() => {}} />
    </div>
    <div class="TimeUp__scrim" aria-hidden="true">
      <p class="TimeUp__card">{timeUpMessage(model)}</p>
    </div>
  </div>;
}
