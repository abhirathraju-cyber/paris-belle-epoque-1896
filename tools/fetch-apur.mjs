// Building footprints from APUR open data (ODbL), Lambert-93 metres, pages of 3000. Polite: one request at a time.
import { writeFileSync } from 'node:fs';
const u = 'https://carto2.apur.org/apur/rest/services/OPENDATA/EMPRISE_BATIE_PARIS/MapServer/0'; const all = [];
writeFileSync('data/raw/apur-meta.json', await (await fetch(u + '?f=json')).text());
for (let o = 0; ; o += 3000) {
  const p = new URLSearchParams({ f: 'geojson', where: '1=1', geometry: '2.338,48.842,2.378,48.874', geometryType: 'esriGeometryEnvelope', inSR: '4326', outSR: '2154', spatialRel: 'esriSpatialRelIntersects', outFields: '*', orderByFields: 'OBJECTID', resultOffset: o, resultRecordCount: 3000 });
  const j = await (await fetch(u + '/0/query?'.slice(2) + p)).json(); if (!j.features) throw Error(JSON.stringify(j).slice(0, 300));
  all.push(...j.features); console.log(o, j.features.length); if (j.features.length < 3000) break;
}
writeFileSync('data/raw/apur.json', JSON.stringify(all));
