import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseAktios } from '../src/parsers/aktios.ts';
import { parseOcado } from '../src/parsers/ocado.ts';
import { isValidEan13 } from '../src/lib/ean.ts';
import { looksLikeChallenge } from '../src/lib/killswitch.ts';
import { sitemapLocs, PRODUCT_RE } from '../src/sitemap.ts';
import { fx } from './helpers.ts';

test('EAN-13: dígito de control', () => {
  assert.equal(isValidEan13('8480000123459'), true);
  assert.equal(isValidEan13('8480000123458'), false);
  assert.equal(isValidEan13('848000012345'), false);
});

test('Aktios: EAN, precio, precio unidad, nombre', () => {
  assert.deepEqual(parseAktios(fx('aktios-ficha.html')),
    { gtin13: '8480000123459', price: 0.95, unitPrice: 0.95, name: 'Leche Entera Brik 1 L', available: true });
});

test('Aktios: ficha vacía (precio solo por /api/) → null, no se inventa nada', () => {
  assert.equal(parseAktios(fx('aktios-vacia.html')), null);
});

test('Aktios: EAN con dígito de control mal → se descarta', () => {
  assert.equal(parseAktios(fx('aktios-ficha.html').replace('8480000123459', '8480000123458')), null);
});

test('Ocado: JSON-LD + EAN de «Características»', () => {
  const p = parseOcado(fx('ocado-ficha.html'))!;
  assert.equal(p.gtin13, '8437000111221'); assert.equal(p.price, 6.49); assert.equal(p.available, true); assert.equal(p.sku, '12345');
});

test('Ocado: gtin13 en JSON-LD, ofertas en array, agotado', () => {
  const p = parseOcado(fx('ocado-gtin.html'))!;
  assert.equal(p.gtin13, '8412078003210'); assert.equal(p.price, 0.89); assert.equal(p.available, false);
});

test('Reto anti-bots detectado aunque llegue con 200', () => {
  assert.equal(looksLikeChallenge(fx('reto-cloudflare.html')), true);
  assert.equal(looksLikeChallenge(fx('aktios-ficha.html')), false);
});

test('Sitemap: índice y urlset, filtro de fichas', () => {
  const idx = sitemapLocs('<sitemapindex><sitemap><loc>https://h/s1.xml</loc></sitemap></sitemapindex>');
  assert.deepEqual(idx.sitemaps, ['https://h/s1.xml']);
  const set = sitemapLocs('<urlset><url><loc>https://h/es/p/leche/123</loc></url><url><loc>https://h/es/c/lacteos</loc></url></urlset>');
  assert.deepEqual(set.urls.filter(u => PRODUCT_RE.aktios.test(new URL(u).pathname)), ['https://h/es/p/leche/123']);
});
