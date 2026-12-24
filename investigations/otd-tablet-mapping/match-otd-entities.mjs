#!/usr/bin/env node
/**
 * Matches OpenTabletDriver configs (otd-tablets.json) to DrawTabData tablet
 * EntityIds, joins the hand-made verdicts in otd-entity-audit.json, and prints
 * the result as JSON.
 *
 * Usage:
 *   node match-otd-entities.mjs /path/to/DrawTabData > otd-entity-matches.json
 *
 * How a config is matched, always within one brand:
 *   1. Model number: the OTD name holds our Model.Id, in parentheses or after
 *      the vendor name. A Model.Id that several tablets share is settled by
 *      active area.
 *   2. Marketing name: the OTD name after the vendor equals our Model.Name,
 *      ignoring case and punctuation. Never a substring, so "Kamvas 24" does
 *      not match "Kamvas 24 Plus".
 * Active area (within 2 mm) only confirms a match, as "id+area" or
 * "name+area". It never makes one: OTD's "Huion H690" is the same size as the
 * unrelated H320M.
 *
 * Ported from DrawTabDataExplorer src/lib/otd-entity-match.ts.
 */

import { readFileSync, readdirSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const AREA_TOLERANCE_MM = 2;

/** Our brand code -> OTD vendor folder, for the brands present in both. */
const OTD_VENDOR_BY_BRAND = {
	WACOM: 'Wacom',
	HUION: 'Huion',
	XPPEN: 'XP-Pen',
	UGEE: 'UGEE',
	GAOMON: 'Gaomon',
	XENCELABS: 'XenceLabs',
};

const here = dirname(fileURLToPath(import.meta.url));
const readJson = (path) => JSON.parse(readFileSync(path, 'utf8'));
const norm = (s) => s.replace(/[^a-z0-9]/gi, '').toUpperCase();

function ourArea(tablet) {
	const d = tablet.Digitizer?.Dimensions;
	return d && d.Width != null && d.Height != null ? { w: +d.Width, h: +d.Height } : null;
}

function areaClose(a, b) {
	return (
		!!a &&
		!!b &&
		Math.abs(a.w - b.w) <= AREA_TOLERANCE_MM &&
		Math.abs(a.h - b.h) <= AREA_TOLERANCE_MM
	);
}

/** The OTD name without its leading vendor name. */
function withoutVendor(name, vendor) {
	return name.toLowerCase().startsWith(`${vendor.toLowerCase()} `)
		? name.slice(vendor.length).trim()
		: name;
}

/** Possible model numbers in an OTD name: the one in parentheses first. */
function candidateIds(name, vendor) {
	const out = [];
	const paren = name.match(/\(([^)]+)\)/);
	if (paren) out.push(paren[1]);
	out.push(withoutVendor(name, vendor).replace(/\s*\([^)]*\)\s*/g, ''));
	return out.map(norm).filter(Boolean);
}

function groupBy(items, keyOf) {
	const groups = new Map();
	for (const item of items) {
		const key = keyOf(item);
		if (!key) continue;
		if (!groups.has(key)) groups.set(key, []);
		groups.get(key).push(item);
	}
	return groups;
}

function findMatch(config, byId, byName) {
	const { widthMM, heightMM } = config.specs;
	const area = widthMM != null && heightMM != null ? { w: widthMM, h: heightMM } : null;
	const sameSize = (t) => areaClose(area, ourArea(t));
	const name = config.name ?? '';

	for (const id of candidateIds(name, config.vendor)) {
		const hits = byId.get(id) ?? [];
		if (hits.length === 1) {
			return { tablet: hits[0], basis: sameSize(hits[0]) ? 'id+area' : 'id' };
		}
		const sized = hits.filter(sameSize);
		if (sized.length === 1) return { tablet: sized[0], basis: 'id+area' };
	}

	let hits = byName.get(norm(withoutVendor(name, config.vendor))) ?? [];
	if (hits.length > 1) hits = hits.filter(sameSize);
	if (hits.length === 1) {
		return { tablet: hits[0], basis: sameSize(hits[0]) ? 'name+area' : 'name' };
	}
	return { tablet: null, basis: 'none' };
}

const dataRepo = process.argv[2];
if (!dataRepo) {
	console.error('Usage: node match-otd-entities.mjs /path/to/DrawTabData');
	process.exit(2);
}

const tabletDir = join(dataRepo, 'data', 'tablets');
const tablets = readdirSync(tabletDir)
	.filter((f) => f.endsWith('-tablets.json'))
	.sort()
	.flatMap((f) => Object.values(readJson(join(tabletDir, f))).flat())
	.filter((t) => t?.Model);
const otd = readJson(join(here, 'otd-tablets.json'));
const { audits } = readJson(join(here, 'otd-entity-audit.json'));

const matches = [];
for (const [brand, vendor] of Object.entries(OTD_VENDOR_BY_BRAND)) {
	const ours = tablets.filter((t) => t.Model.Brand === brand);
	const byId = groupBy(ours, (t) => norm(t.Model.Id));
	const byName = groupBy(ours, (t) => norm(t.Model.Name));
	for (const config of otd.tablets.filter((t) => t.vendor === vendor)) {
		const { tablet, basis } = findMatch(config, byId, byName);
		const entityId = tablet?.Meta.EntityId ?? null;
		const area = tablet && ourArea(tablet);
		matches.push({
			otdFile: config.file,
			otdName: config.name,
			otdVendor: config.vendor,
			otdWidthMM: config.specs.widthMM,
			otdHeightMM: config.specs.heightMM,
			entityId,
			modelId: tablet?.Model.Id ?? null,
			modelName: tablet?.Model.Name ?? null,
			ourWidthMM: area?.w ?? null,
			ourHeightMM: area?.h ?? null,
			basis,
			audit: entityId ? (audits[`${config.file}|${entityId}`] ?? 'unreviewed') : null,
		});
	}
}

// Verdicts whose pairing the matcher no longer produces.
const produced = new Set(matches.map((m) => `${m.otdFile}|${m.entityId}`));
for (const key of Object.keys(audits).filter((k) => !produced.has(k))) {
	console.error(`Verdict with no current match: ${key} (${audits[key]})`);
}

const tally = (key) =>
	matches.reduce((acc, m) => ({ ...acc, [m[key]]: (acc[m[key]] ?? 0) + 1 }), {});
console.error(`${matches.length} configs`, tally('basis'), tally('audit'));
console.log(JSON.stringify({ otdCommit: otd.source.commit, matches }, null, 2));
