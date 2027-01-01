document.title = 'One last fix · Chuks offline rehearsal';
document.body.append(document.getElementById('rehearsal').content.cloneNode(true));
document.getElementById('screen').append(avatarElement);

const button = document.getElementById('play');
const statusLabel = document.getElementById('status');
const stateLabel = document.getElementById('state');
const intro = document.getElementById('intro');
const lines = document.getElementById('lines');

// Each beat owns the delay until the next one. Only one timer can be pending.
const beats = [
    { state: 'thinking', ms: 2000, source: 'John · Hotkey', text: 'F9' },
    { state: 'talking', ms: 5000, source: 'Chuks',
        text: 'John just said “one last tiny fix.” Start the clock.' },
    { state: 'idle', ms: 1000 },
    { state: 'thinking', ms: 2000, source: 'Ada · Chat', text: '!chuks Any update?' },
    { state: 'talking', ms: 6000, source: 'Chuks',
        text: 'The button moved two pixels. Somehow we have a new database.' },
];
let timer;

function showState(state) {
    setAvatarState(state);
    stateLabel.textContent = state;
}

function finish(message) {
    clearTimeout(timer);
    timer = undefined;
    showState('idle');
    button.textContent = 'Replay scene';
    statusLabel.textContent = message;
}

function playBeat(index) {
    const beat = beats[index];
    if (!beat) {
        finish('Scene complete');
        return;
    }
    showState(beat.state);
    if (beat.source) {
        const line = document.createElement('div');
        const speaker = document.createElement('h2');
        speaker.textContent = beat.source;
        const caption = document.createElement('p');
        caption.textContent = beat.text;
        line.append(speaker, caption);
        lines.append(line);
    }
    timer = setTimeout(() => playBeat(index + 1), beat.ms);
}

button.addEventListener('click', () => {
    if (timer !== undefined) {
        finish('Stopped');
        return;
    }
    intro.hidden = true;
    lines.replaceChildren();
    button.textContent = 'Stop scene';
    statusLabel.textContent = 'Playing · Esc to stop';
    playBeat(0);
});

document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && timer !== undefined) finish('Stopped');
});
window.addEventListener('pagehide', () => {
    if (timer !== undefined) finish('Stopped');
});
