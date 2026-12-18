#!/usr/bin/env node
'use strict';
// Compare dates reported by the cited sources; this is not a source fetch or a decipherment.
const fs=require('node:fs');
const items=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const keys=['proposedOnset','catalogueStart','historianEvent','lettersFromValencia'];
if(!keys.every(k=>Object.hasOwn(items,k)))throw Error('Missing a source field');
function febDay(s){if(!/^1444-02-(0[1-9]|1[0-9]|2[0-9])$/.test(s))throw Error('Not a valid attested February 1444 date in this check');return Number(s.slice(8))}
const proposed=febDay(items.proposedOnset),start=febDay(items.catalogueStart),historian=febDay(items.historianEvent);
if(!Array.isArray(items.lettersFromValencia)||items.lettersFromValencia.length!==2)throw Error('Expected 2 distinct date groups');
const letters=[...new Set(items.lettersFromValencia.map(febDay))].sort((a,b)=>a-b);
if(letters.length!==2)throw Error('Count distinct letter dates, not individual letters');
process.stdout.write(JSON.stringify({catalogueOffsetDays:start-proposed,historianOffsetDays:historian-proposed,letterOffsetsDays:letters.map(v=>v-proposed),sameDayLetterGroups:letters.filter(v=>v===proposed).length})+'\n');
