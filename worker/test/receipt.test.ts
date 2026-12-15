import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseReceipt, receiptHash, maskSensitive } from '../../web/receipt.js';
import { fx } from './helpers.ts';

const expected: Record<string, string[]> = {
  'ticket-1.txt': ['8410000123456', '8480000123459', '8437000111221'],
  'ticket-2.txt': ['8412078003210', '8423000999112'],
  'ticket-3.txt': ['8480111122334', '8410066000173', '8412345000010'],
  'ticket-4.txt': ['8411111222236', '8470000333347'],
  'ticket-5.txt': ['8480000123459', '8410000123456'],
};

for (const [f, eans] of Object.entries(expected)) {
  test(`Ticket ${f}: EAN correctos y sin líneas de totales`, () => {
    const { lines } = parseReceipt(fx(f));
    assert.deepEqual(lines.filter((l: any) => l.gtin13).map((l: any) => l.gtin13), eans);
    assert.ok(lines.every((l: any) => !/\b(TOTAL|IVA|CAMBIO|EFECTIVO|TARJETA)\b/.test(l.raw)));
  });
}

test('Ticket: precio = último importe de la línea', () => {
  const { lines } = parseReceipt(fx('ticket-2.txt'));
  assert.equal(lines.find((l: any) => l.gtin13 === "8412078003210")!.price, 1.78);
});

test('Ticket: sin EAN o EAN con control malo → asociación manual', () => {
  const { lines } = parseReceipt(fx('ticket-4.txt'));
  assert.equal(lines.find((l: any) => /CODIGO MAL/.test(l.raw))!.manual, true);
  assert.equal(parseReceipt(fx('ticket-5.txt')).lines.find((l: any) => /PLATANO/.test(l.raw))!.manual, true);
});

test('Ticket: tarjeta y socio ocultos como ****1234, EAN intactos', () => {
  const m1 = maskSensitive(fx('ticket-1.txt'));
  assert.ok(m1.includes('****1234')); assert.ok(!m1.includes('4111 1111'));
  assert.ok(m1.includes('8437000111221'));
  const m3 = maskSensitive(fx('ticket-3.txt'));
  assert.ok(m3.includes('****7890')); assert.ok(!m3.includes('001234567890'));
});

test('Ticket: el hash no depende de fecha ni total; el mismo ticket da el mismo hash', async () => {
  const t = fx('ticket-1.txt');
  const h1 = await receiptHash(parseReceipt(t).text);
  const h2 = await receiptHash(parseReceipt(t.replace('12/12/2026 18:42', '13/12/2026 09:00').replace(/TOTAL {2,}8,69/, 'TOTAL 9,99')).text);
  assert.equal(h1, h2);
  assert.notEqual(h1, await receiptHash(parseReceipt(fx('ticket-5.txt')).text));
  assert.match(h1, /^[0-9a-f]{64}$/);
});
