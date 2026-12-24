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
 *   0. Verified overrides (MANUAL_MAPPINGS): explicit OTD file -> DrawTabData
 *      EntityId(s) for confirmed naming mismatches, DrawTabData name typos,
 *      OTD misnamings, and 1-OTD-to-many-DrawTabData configs.
 *   1. Model number: the OTD name holds our Model.Id, in parentheses (with
 *      optional trailing "-U" USB suffix stripped) or after the vendor name
 *      (stripping only revision markers like "(Variant 2)", "(2048)", "(16K)"
 *      — never generation markers like "(2nd Gen)" or "(3rd Gen)"). A Model.Id
 *      that several tablets share is settled by active area.
 *   2. Marketing name: the OTD name after the vendor equals our Model.Name,
 *      ignoring case, punctuation, revision markers, and normalized generation
 *      or size wording ("2nd Gen" <-> "Gen2", "3rd Gen" <-> "3rd", "Small" <->
 *      "S", "Medium" <-> "M"). Never a substring, so "Kamvas 24" does not
 *      match "Kamvas 24 Plus".
 * Active area (within 2 mm) only confirms a match, as "id+area" or
 * "name+area". It never makes one: OTD's "Huion H690" is the same size as the
 * unrelated H320M.
 *
 * Cardinality is computed across the full result set:
 *   - "1:1"       one OTD config <-> one DrawTabData entity
 *   - "many:1"    multiple OTD configs (e.g. hardware/pressure revisions) -> one entity
 *   - "1:many"    one OTD config covers multiple DrawTabData entities (shared USB PID/digitizer)
 *   - "unmatched" no corresponding DrawTabData entity
 *
 * Originally ported from DrawTabDataExplorer src/lib/otd-entity-match.ts.
 */

import { readFileSync, readdirSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const AREA_TOLERANCE_MM = 2;

/** Our brand code -> OTD vendor folder, for all brands present in both. */
const OTD_VENDOR_BY_BRAND = {
	WACOM: 'Wacom',
	HUION: 'Huion',
	XPPEN: 'XP-Pen',
	UGEE: 'UGEE',
	GAOMON: 'Gaomon',
	XENCELABS: 'XenceLabs',
	VEIKK: 'VEIKK',
};

/**
 * Verified manual mappings keyed by OTD config file.
 * Values are arrays of DrawTabData EntityIds (length > 1 indicates a 1:many config).
 */
const MANUAL_MAPPINGS = {
	// Wacom 1:many (single OTD config covers multiple DrawTabData entities)
	'Wacom/DTH-2700.json': ['wacom.tablet.dth2700', 'wacom.tablet.dtk2700'], // PIDs 0x32b (touch) + 0x32a (non-touch)
	'Wacom/DTZ-2100.json': ['wacom.tablet.dtz2100', 'wacom.tablet.dtz2100d'], // same PID 0x3f (2005 & 2007 display rev)
	'Wacom/PTH-651.json': ['wacom.tablet.pth651', 'wacom.tablet.pth651se'], // same PID 0x315 (Special Edition colorway)

	// Huion verified naming / word-order / revision matches
	'Huion/Kamvas 16.json': ['huion.tablet.unkkamvas16_2019'],
	'Huion/Kamvas 20.json': ['huion.tablet.unkkamvas20_2019'],
	'Huion/Kamvas Pro 16.json': ['huion.tablet.unkkamvaspro16_2019'],
	'Huion/Kamvas Pro 16 Plus (4k).json': ['huion.tablet.gt1562'], // DrawTabData: "Kamvas Pro 16 4K Plus"
	'Huion/Kamvas Pro 19 (4K).json': ['huion.tablet.gt1902'], // DrawTabData: "Kamvas Pro 19"
	'Huion/Kamvas Pro 22 (2019).json': ['huion.tablet.gt2201'], // DrawTabData gt2201 is 2019 (gt221 is 2018)
	'Huion/WH1409.json': ['huion.tablet.wh14098192'], // OTD maxPressure 8191 -> WH1409(8192)

	// XP-Pen verified misnaming / revision / 1:many matches
	'XP-Pen/Artist 16 Pro.json': ['xppen.tablet.id160fe'], // OTD #2330 / PR #2332: actually Artist Pro 16 (ID160FE)
	'XP-Pen/Artist Pro 24 (Gen2).json': ['xppen.tablet.md240uh', 'xppen.tablet.md240qh'], // shared PID 0x095c (4K + 165Hz)
	'XP-Pen/Star 05 V3.json': ['xppen.tablet.star05'], // 8192-pressure Star 05 Wireless
	'XP-Pen/Star G430S V2.json': ['xppen.tablet.g430s'], // lower-LPI revision sharing PID 0x0913

	// UGEE revision family (M708 V1/V2/V3 -> ugee.tablet.m708)
	'UGEE/M708 V2.json': ['ugee.tablet.m708'],
	'UGEE/M708 V3.json': ['ugee.tablet.m708'],

	// Gaomon
	'Gaomon/M10K.json': ['gaomon.tablet.m10k2018'], // OTD maxPressure 8191 -> M10K 2018

	// XenceLabs 1:many
	'XenceLabs/Pen Tablet Medium.json': ['xencelabs.tablet.bph1212wv1', 'xencelabs.tablet.bph1212wv2'], // PID 0x5201 covers V1 + V2 variant
};

const REVISION_PAREN_RE = /\s*\((?:Variant\s*\d+|2048|16K)\)\s*/gi;

const here = dirname(fileURLToPath(import.meta.url));
const readJson = (path) => JSON.parse(readFileSync(path, 'utf8'));
const norm = (s) => s.replace(/[^a-z0-9]/gi, '').toUpperCase();

/** Canonicalize marketing names for exact (non-substring) comparison. */
function normMarketing(s) {
	return norm(
		s
			.replace(REVISION_PAREN_RE, ' ')
			.replace(/\b2nd\s*Gen\b/gi, 'GEN2')
			.replace(/\b3rd\s*Gen\b/gi, '3RD')
			.replace(/\bGen\s*(\d+)\b/gi, 'GEN$1')
			.replace(/\bSmall\b/gi, 'S')
			.replace(/\bMedium\b/gi, 'M')
			.replace(/\bLarge\b/gi, 'L'),
	);
}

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
	if (paren) {
		out.push(paren[1]);
		if (/-U$/i.test(paren[1])) out.push(paren[1].replace(/-U$/i, ''));
	}
	const rest = withoutVendor(name, vendor).replace(REVISION_PAREN_RE, ' ').trim();
	out.push(rest);
	return [...new Set(out.map(norm).filter(Boolean))];
}

/** Possible marketing names in an OTD name (with and without parenthetical model ID). */
function candidateNames(name, vendor) {
	const rest = withoutVendor(name, vendor);
	const out = [normMarketing(rest)];
	// Also try stripping a parenthetical model code like "(PL-800-U)" or "(IT640)"
	// while keeping generation qualifiers like "(2nd Gen)" or "(Gen 3)".
	const withoutModelParen = rest.replace(/\s*\((?!.*(?:gen|20\d\d|4k|2\.5k))[^)]+\)\s*/gi, ' ');
	if (withoutModelParen !== rest) out.push(normMarketing(withoutModelParen));
	return [...new Set(out.filter(Boolean))];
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

function findMatch(config, byId, byName, byEntityId) {
	const { widthMM, heightMM } = config.specs;
	const area = widthMM != null && heightMM != null ? { w: widthMM, h: heightMM } : null;
	const sameSize = (t) => areaClose(area, ourArea(t));
	const name = config.name ?? '';

	if (MANUAL_MAPPINGS[config.file]) {
		const resolved = MANUAL_MAPPINGS[config.file].map((eid) => byEntityId.get(eid)).filter(Boolean);
		if (resolved.length > 0) {
			return { tablets: resolved, basis: 'manual' };
		}
	}

	for (const id of candidateIds(name, config.vendor)) {
		const hits = byId.get(id) ?? [];
		if (hits.length === 1) {
			return { tablets: [hits[0]], basis: sameSize(hits[0]) ? 'id+area' : 'id' };
		}
		const sized = hits.filter(sameSize);
		if (sized.length === 1) return { tablets: [sized[0]], basis: 'id+area' };
	}

	for (const cname of candidateNames(name, config.vendor)) {
		let hits = byName.get(cname) ?? [];
		if (hits.length > 1) hits = hits.filter(sameSize);
		if (hits.length === 1) {
			return { tablets: [hits[0]], basis: sameSize(hits[0]) ? 'name+area' : 'name' };
		}
	}
	return { tablets: [], basis: 'none' };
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
const byEntityId = new Map(tablets.map((t) => [t.Meta.EntityId, t]));
const otd = readJson(join(here, 'otd-tablets.json'));
const { audits } = readJson(join(here, 'otd-entity-audit.json'));

const matches = [];
for (const [brand, vendor] of Object.entries(OTD_VENDOR_BY_BRAND)) {
	const ours = tablets.filter((t) => t.Model.Brand === brand);
	const byId = groupBy(ours, (t) => norm(t.Model.Id));
	const byName = groupBy(ours, (t) => normMarketing(t.Model.Name));
	for (const config of otd.tablets.filter((t) => t.vendor === vendor)) {
		const { tablets: matched, basis } = findMatch(config, byId, byName, byEntityId);
		const primary = matched[0] ?? null;
		const entityId = primary?.Meta.EntityId ?? null;
		const entityIds = matched.map((t) => t.Meta.EntityId);
		const area = primary && ourArea(primary);
		matches.push({
			otdFile: config.file,
			otdName: config.name,
			otdVendor: config.vendor,
			otdWidthMM: config.specs.widthMM,
			otdHeightMM: config.specs.heightMM,
			entityId,
			entityIds,
			modelId: primary?.Model.Id ?? null,
			modelName: primary?.Model.Name ?? null,
			ourWidthMM: area?.w ?? null,
			ourHeightMM: area?.h ?? null,
			basis,
			cardinality: 'unmatched', // filled below
			audit: entityId ? (audits[`${config.file}|${entityId}`] ?? 'unreviewed') : null,
		});
	}
}

// Compute cardinality across all rows.
const entityUseCount = new Map();
for (const m of matches) {
	for (const eid of m.entityIds) {
		entityUseCount.set(eid, (entityUseCount.get(eid) ?? 0) + 1);
	}
}
for (const m of matches) {
	if (m.entityIds.length === 0) {
		m.cardinality = 'unmatched';
	} else if (m.entityIds.length > 1) {
		m.cardinality = '1:many';
	} else if ((entityUseCount.get(m.entityIds[0]) ?? 0) > 1) {
		m.cardinality = 'many:1';
	} else {
		m.cardinality = '1:1';
	}
}

// Verdicts whose pairing the matcher no longer produces.
const produced = new Set(matches.map((m) => `${m.otdFile}|${m.entityId}`));
for (const key of Object.keys(audits).filter((k) => !produced.has(k))) {
	console.error(`Verdict with no current match: ${key} (${audits[key]})`);
}

const tally = (key) =>
	matches.reduce((acc, m) => ({ ...acc, [m[key]]: (acc[m[key]] ?? 0) + 1 }), {});
console.error(`${matches.length} configs`, tally('basis'), tally('cardinality'), tally('audit'));
console.log(JSON.stringify({ otdCommit: otd.source.commit, matches }, null, 2));
