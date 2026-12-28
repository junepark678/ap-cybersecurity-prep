// What the page gives the chunk of the scratch paper and the calculator (#721): its Preact, its words, its keys. The
// chunk is a script of its own (`scripts/paper-chunk.mjs`) and takes these from here, so that there is one of each.
import * as preact from 'preact';
import * as hooks from 'preact/hooks';
import * as jsx from 'preact/jsx-runtime';
import { Icon } from '../../../components';
import { parseTex, splitMath } from '../../../content/math';
import { linear, mathElement, mathLayout, speak } from '../../../render/math';
import { fill, trainerText } from '../../../text/trainer';
import { paperText } from '../../../text/trainer-paper';
import { setText } from '../../../text/trainer-set';
import { hiddenSides, useFinish } from '../finish';
import { Keys, useTextZoom } from '../Keys';
import { EDGE, still } from '../swipe';

export const SHARED = {
  'preact': preact, 'preact/hooks': hooks, 'preact/jsx-runtime': jsx,
  'components': { Icon },
  'content/math': { parseTex, splitMath },
  'render/math': { linear, mathElement, mathLayout, speak },
  'text/trainer': { fill, trainerText },
  'text/trainer-paper': { paperText },
  'text/trainer-set': { setText },
  'shell/phone/finish': { hiddenSides, useFinish },
  'shell/phone/Keys': { Keys, useTextZoom },
  'shell/phone/swipe': { EDGE, still },
} as const;

(globalThis as { __apcyShared?: unknown }).__apcyShared = SHARED;
