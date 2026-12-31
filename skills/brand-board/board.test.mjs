// node --test board.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { board, inkOn, ratio } from './board.mjs';
const tokens = { name: 'T', fonts: 'family=Figtree', display: 'x', body: 'y', colors: [{ token: 'sage', name: 'Sage', hex: '#5E8C6A', job: 'Leaf' }, { token: 'pine', name: 'Pine', hex: '#1E2A22', job: 'Text' }, { token: 'mist', name: 'Mist', hex: '#F4F7F2', job: 'Page' }] };
const row = s => `<div class="row" style="height:200px">${s}</div>`;
test('each swatch carries its own name and hex', () => { const h = board(tokens, row('@bars')).main; assert.match(h, /var\(--sage\);color:#\w+"><b>Sage<\/b><span>#5E8C6A/); });
test('text on every swatch reaches 4.5:1, even mid-tones', () => { for (const c of tokens.colors) assert.ok(ratio(c.hex, inkOn(c.hex, tokens.colors)) >= 4.5, c.name); });
test('a colour typed into the layout is refused', () => assert.throws(() => board(tokens, row('<p style="color:#E4351F">x</p>')), /written by hand/));
test('a token the palette lacks is refused', () => assert.throws(() => board(tokens, row('<p style="color:var(--plum)">x</p>')), /plum/));
test('height is the sum of the rows, and pictures get their address', () => { const b = board(tokens, row('<img src="@a.svg">') + row(''), f => `/x/${f}`); assert.equal(b.height, 400); assert.match(b.main, /src="\/x\/a\.svg"/); });
