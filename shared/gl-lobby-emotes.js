// Use the same sampler and streaming cells as the auditorium and both transitions.
import './gl-emotes.js';

export const createLobbyAtlas = (gl, options) => window.GLEmotes.create(gl, { budget: 1, ...options });
