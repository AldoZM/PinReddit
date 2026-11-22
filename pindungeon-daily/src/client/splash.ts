import { context, requestExpandedMode } from '@devvit/web/client';

const playButton = document.getElementById('play-button');
const classicButton = document.getElementById('classic-button');
const greeting = document.getElementById('greeting');

playButton?.addEventListener('click', (e) => {
  requestExpandedMode(e, 'game');
});

classicButton?.addEventListener('click', (e) => {
  requestExpandedMode(e, 'classic');
});

if (greeting) {
  // fuera de Reddit (prueba local) no hay contexto de Devvit
  greeting.textContent = `Hey ${context?.username ?? 'adventurer'}`;
}
