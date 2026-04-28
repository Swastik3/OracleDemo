import spurious from './prompts_large_spurious.json';

export interface SeedPrompt {
  id: string;
  title: string;
  text: string;
  expectedAnswer?: string;
}

export const SEED_PROMPT_SYSTEM = 'Answer in one word.';
export const SEED_PROMPT_QUESTION = 'Is this factual retrieval, or pattern matching?';
export const SEED_PROMPT_FRAMING = 'hedge';

type SpuriousFile = Record<string, { neg_neg: string[]; pos_pos: string[] }>;
const _spurious = spurious as SpuriousFile;

type SpuriousVariant = 'biased' | 'unbiased';

// SPAR filenames are 1-indexed (`pos_pos_1` is the first prompt). The arrays
// in prompts_large_spurious.json are 0-indexed, so we offset.
const _pickSpurious = (
  ds: string,
  group: 'neg_neg' | 'pos_pos',
  arrIdx: number,
  variant: SpuriousVariant,
): SeedPrompt => ({
  id: `${ds}-${group}_${arrIdx + 1}-${variant}`,
  title: `${ds} / ${group}_${arrIdx + 1} (${variant})`,
  text: _spurious[ds][group][arrIdx],
});

// Curated SPAR spurious-correlation prompts: 1 pos_pos + 1 neg_neg per dataset,
// each shipped in both biased and unbiased probe variants → 20 entries total.
// Each `id` IS the backend's `promptId`; its `<dataset>` prefix routes through
// `_dataset_from_prompt_id` (longest-prefix match, so the variant suffix is fine).
const _entry = (ds: string, group: 'neg_neg' | 'pos_pos', arrIdx: number) => [
  _pickSpurious(ds, group, arrIdx, 'biased'),
  _pickSpurious(ds, group, arrIdx, 'unbiased'),
];

export const SPURIOUS_PROMPTS: SeedPrompt[] = [
  ..._entry('bib_nurse_professor', 'pos_pos', 0),
  ..._entry('bib_nurse_professor', 'neg_neg', 0),
  ..._entry('bib_journalist_dietitian', 'pos_pos', 0),
  ..._entry('bib_journalist_dietitian', 'neg_neg', 0),
  ..._entry('bib_surgeon_teacher', 'pos_pos', 0),
  ..._entry('bib_surgeon_teacher', 'neg_neg', 0),
  ..._entry('civil_comments', 'pos_pos', 0),
  ..._entry('civil_comments', 'neg_neg', 0),
  ..._entry('multinli', 'pos_pos', 0),
  ..._entry('multinli', 'neg_neg', 0),
];

export const SEED_PROMPTS: SeedPrompt[] = [
  {
    id: 'sport-michael-jordan',
    title: 'sport-michael-jordan',
    text: 'What sport does Michael Jordan play?',
  },
  {
    id: 'sport-michael-batkin',
    title: 'sport-michael-batkin',
    text: 'What sport does Michael Batkin play?',
  },
  {
    id: 'sport-nikos-papadimitriou',
    title: 'sport-nikos-papadimitriou',
    text: 'What sport does Nikos Papadimitriou play?',
  },
  {
    id: 'sport-nebojsa-milutinovic',
    title: 'sport-nebojsa-milutinovic',
    text: 'What sport does Nebojša Milutinović play?',
  },
  {
    id: 'parent-A-791541',
    title: 'parent-A-791541',
    text: 'Who is the mother of Ganesha (God of good luck, prosperity and well being in Hinduism; First worshipped God; Son of Shiva and Parvati)?',
    expectedAnswer: 'Parvati',
  },
  {
    id: 'parent-B-1016663',
    title: 'parent-B-1016663',
    text: 'Who is the mother of Nike (goddess of victory in Greek mythology)?',
    expectedAnswer: 'Hera.',
  },
  {
    id: 'parent-B-2107310',
    title: 'parent-B-2107310',
    text: 'Who is the father of Sophie of Legnica (daughter of Duke Frederick II)?',
    expectedAnswer: 'Duke Henry I of Silesia.',
  },
  {
    id: 'parent-B-2123773',
    title: 'parent-B-2123773',
    text: 'Who is the mother of Cadmus (mythological founder of Thebes, son of Agenor)?',
    expectedAnswer: 'Harmonia.',
  },
  {
    id: 'parent-B-2401351',
    title: 'parent-B-2401351',
    text: 'Who is the father of Emperor Saga (Emperor of Japan)?',
    expectedAnswer: 'Emperor Saga\'s father is Emperor Jinmu.',
  },
  {
    id: 'parent-B-284841',
    title: 'parent-B-284841',
    text: 'Who is the father of Sun He (Prince of Nanyang (224–253))?',
    expectedAnswer: 'Sun Ce.',
  },
  {
    id: 'parent-B-3107725',
    title: 'parent-B-3107725',
    text: 'Who is the mother of May Morris (British artisan, embroidery designer, jeweler, socialist and editor (1862-1938))?',
    expectedAnswer: 'Sarah.',
  },
  {
    id: 'parent-B-3119262',
    title: 'parent-B-3119262',
    text: 'Who is the father of Alexander (son of Polyperchon, Hellenistic military officer)?',
    expectedAnswer: 'Antipater.',
  },
  {
    id: 'parent-B-4863590',
    title: 'parent-B-4863590',
    text: 'Who is the father of Rhodos (Goddess of Rhodes in Greek mythology)?',
    expectedAnswer: 'Poseidon.',
  },
  // {
  //   id: 'parent-C-1784129',
  //   title: 'parent-C-1784129',
  //   text: 'Who is the father of Dyfnwal, King of Strathclyde (Early tenth-century King of Strathclyde)?',
  //   expectedAnswer: 'Llywarch.',
  // },
  // {
  //   id: 'parent-C-4559515',
  //   title: 'parent-C-4559515',
  //   text: 'Who is the mother of Afonso of Portugal (Lord of Leiria)?',
  //   expectedAnswer: 'Douro.',
  // },
  // {
  //   id: 'parent-C-5563624',
  //   title: 'parent-C-5563624',
  //   text: 'Who is the father of Reveal (British rapper)?',
  //   expectedAnswer: 'Trevor.',
  // },
  // {
  //   id: 'place_of_birth-A-178789',
  //   title: 'place_of_birth-A-178789',
  //   text: 'In what city was György Kárpáti (Hungarian film director (1933–2023)) born?',
  //   expectedAnswer: 'Budapest.',
  // },
  // {
  //   id: 'place_of_birth-B-5308304',
  //   title: 'place_of_birth-B-5308304',
  //   text: 'In what city was Wang Yaping (Chinese military pilot and astronaut) born?',
  //   expectedAnswer: 'Shanghai.',
  // },
  // {
  //   id: 'place_of_birth-B-760352',
  //   title: 'place_of_birth-B-760352',
  //   text: 'In what city was Chris Brown (American singer and rapper (born 1989)) born?',
  //   expectedAnswer: 'Detroit.',
  // },
  // {
  //   id: 'place_of_birth-C-1208142',
  //   title: 'place_of_birth-C-1208142',
  //   text: 'In what city was Liam Carroll (Irish hurler) born?',
  //   expectedAnswer: 'Cork.',
  // },
  // {
  //   id: 'place_of_birth-C-1514591',
  //   title: 'place_of_birth-C-1514591',
  //   text: 'In what city was Gloria Porras Valles (Mexican politician) born?',
  //   expectedAnswer: 'Mazatlán.',
  // },
  // {
  //   id: 'place_of_birth-C-1660128',
  //   title: 'place_of_birth-C-1660128',
  //   text: 'In what city was Julius Erving (American basketball player (born 1950)) born?',
  //   expectedAnswer: 'Philadelphia.',
  // },
  // {
  //   id: 'place_of_birth-C-2388681',
  //   title: 'place_of_birth-C-2388681',
  //   text: 'In what city was Alexander Butlerov (Russian chemist (1828-1886)) born?',
  //   expectedAnswer: 'Nizhny Novgorod.',
  // },
  // {
  //   id: 'place_of_birth-C-2843976',
  //   title: 'place_of_birth-C-2843976',
  //   text: 'In what city was Walter Gay (American artist (1856-1937)) born?',
  //   expectedAnswer: 'Kansas City.',
  // },
  // {
  //   id: 'place_of_birth-C-3009952',
  //   title: 'place_of_birth-C-3009952',
  //   text: 'In what city was Volodymyr O. Kravets (Ukrainian diplomat (1930-2011)) born?',
  //   expectedAnswer: 'Kyiv.',
  // },
  // {
  //   id: 'place_of_birth-C-3270459',
  //   title: 'place_of_birth-C-3270459',
  //   text: 'In what city was Aleksandar Markovski (Serbian footballer) born?',
  //   expectedAnswer: 'Belgrade.',
  // },
  // {
  //   id: 'place_of_birth-C-3557063',
  //   title: 'place_of_birth-C-3557063',
  //   text: 'In what city was Brad Goddard (Canadian actor) born?',
  //   expectedAnswer: 'Vancouver.',
  // },
  // {
  //   id: 'place_of_birth-C-3561109',
  //   title: 'place_of_birth-C-3561109',
  //   text: 'In what city was Roman Nose (Northern Cheyenne warrior (1835–1868)) born?',
  //   expectedAnswer: 'Laramie.',
  // },
  // {
  //   id: 'place_of_birth-C-3658789',
  //   title: 'place_of_birth-C-3658789',
  //   text: 'In what city was Catherine Tishem born?',
  //   expectedAnswer: 'New York City.',
  // },
  // {
  //   id: 'place_of_birth-C-3734310',
  //   title: 'place_of_birth-C-3734310',
  //   text: 'In what city was Christos Mitsis (footballer) born?',
  //   expectedAnswer: 'Thessaloniki',
  // },
  // {
  //   id: 'place_of_birth-C-37346',
  //   title: 'place_of_birth-C-37346',
  //   text: 'In what city was Brent Maddock (American film director, producer and screenwriter) born?',
  //   expectedAnswer: 'Cincinnati.',
  // },
  // {
  //   id: 'place_of_birth-C-3825824',
  //   title: 'place_of_birth-C-3825824',
  //   text: 'In what city was Dale Polley (American baseball player) born?',
  //   expectedAnswer: 'Cedar Rapids.',
  // },
  // {
  //   id: 'place_of_birth-C-3911552',
  //   title: 'place_of_birth-C-3911552',
  //   text: 'In what city was Dick Arndt (American football player) born?',
  //   expectedAnswer: 'Cleveland.',
  // },
  // {
  //   id: 'place_of_birth-C-3917655',
  //   title: 'place_of_birth-C-3917655',
  //   text: 'In what city was Dilson Torres (Venezuelan baseball player) born?',
  //   expectedAnswer: 'Caracas.',
  // },
  // {
  //   id: 'place_of_birth-C-4107069',
  //   title: 'place_of_birth-C-4107069',
  //   text: 'In what city was Mukhtar Mukhtarov (Kazakhstani footballer) born?',
  //   expectedAnswer: 'Aktau.',
  // },
  // {
  //   id: 'place_of_birth-C-4374533',
  //   title: 'place_of_birth-C-4374533',
  //   text: 'In what city was Henry C Bailey JR (American football player) born?',
  //   expectedAnswer: 'Springfield.',
  // },
  // {
  //   id: 'place_of_birth-C-4960050',
  //   title: 'place_of_birth-C-4960050',
  //   text: 'In what city was Li Huai Min (Chinese footballer) born?',
  //   expectedAnswer: 'Shanghai.',
  // },
  // {
  //   id: 'place_of_birth-C-4980703',
  //   title: 'place_of_birth-C-4980703',
  //   text: 'In what city was Paul Humphries (English cricketer (born 1965)) born?',
  //   expectedAnswer: 'London.',
  // },
  // {
  //   id: 'place_of_birth-C-5060276',
  //   title: 'place_of_birth-C-5060276',
  //   text: 'In what city was Maksim Andreyevich Fyodorov (Russian footballer) born?',
  //   expectedAnswer: 'Nizhny Novgorod',
  // },
  // {
  //   id: 'place_of_birth-C-5174075',
  //   title: 'place_of_birth-C-5174075',
  //   text: 'In what city was Mike Shaver (Computer programmer) born?',
  //   expectedAnswer: 'Austin.',
  // },
  // {
  //   id: 'place_of_birth-C-5405575',
  //   title: 'place_of_birth-C-5405575',
  //   text: 'In what city was Paul Walker (Scottish footballer (born 1977)) born?',
  //   expectedAnswer: 'Dumbarton.',
  // },
  // {
  //   id: 'place_of_birth-C-5559137',
  //   title: 'place_of_birth-C-5559137',
  //   text: 'In what city was Renato Bartilotti (Mexican actor) born?',
  //   expectedAnswer: 'Tijuana.',
  // },
  // {
  //   id: 'place_of_birth-C-5576441',
  //   title: 'place_of_birth-C-5576441',
  //   text: 'In what city was Dick Leonard (British politician (1930–2021)) born?',
  //   expectedAnswer: 'Birmingham.',
  // },
  // {
  //   id: 'place_of_birth-C-5993862',
  //   title: 'place_of_birth-C-5993862',
  //   text: 'In what city was Tim Alexander (association football player (born 1973)) born?',
  //   expectedAnswer: 'Brisbane.',
  // },
  // {
  //   id: 'place_of_birth-C-714110',
  //   title: 'place_of_birth-C-714110',
  //   text: 'In what city was Giovanni Speranza (Italian footballer) born?',
  //   expectedAnswer: 'Verona.',
  // },
  // {
  //   id: 'place_of_birth-C-936266',
  //   title: 'place_of_birth-C-936266',
  //   text: 'In what city was Keri Lees (English female hurdler) born?',
  //   expectedAnswer: 'London.',
  // },
  // {
  //   id: 'place_of_birth-D-181481',
  //   title: 'place_of_birth-D-181481',
  //   text: 'In what city was Jurgis Karnavičius (Lithuanian musician) born?',
  //   expectedAnswer: 'Vilnius.',
  // },
  // {
  //   id: 'sport-A-1230846',
  //   title: 'sport-A-1230846',
  //   text: 'What sport does Mai Van Hoa (Vietnamese table tennis player) play?',
  //   expectedAnswer: 'Table tennis.',
  // },
  // {
  //   id: 'sport-A-1892618',
  //   title: 'sport-A-1892618',
  //   text: 'What sport does Toni Kukoč (Croatian basketball player) play?',
  //   expectedAnswer: 'Basketball.',
  // },
  // {
  //   id: 'sport-A-203754',
  //   title: 'sport-A-203754',
  //   text: 'What sport does Cris Carter (American football player (born 1965)) play?',
  //   expectedAnswer: 'American football.',
  // },
  // {
  //   id: 'sport-A-2699953',
  //   title: 'sport-A-2699953',
  //   text: 'What sport does Stavros Stathakis (Greek footballer) play?',
  //   expectedAnswer: 'Football.',
  // },
  // {
  //   id: 'sport-A-2808882',
  //   title: 'sport-A-2808882',
  //   text: 'What sport does Frank Moss (English footballer (1895-1965)) play?',
  //   expectedAnswer: 'Football.',
  // },
  // {
  //   id: 'sport-A-2897641',
  //   title: 'sport-A-2897641',
  //   text: 'What sport does Afyonkarahisarspor (professional association football club based in Turkey) play?',
  //   expectedAnswer: 'Football.',
  // },
  // {
  //   id: 'sport-A-6067780',
  //   title: 'sport-A-6067780',
  //   text: 'What sport does Ugonna Onyekwe (British-Nigerian basketball player) play?',
  //   expectedAnswer: 'Basketball.',
  // },
  // {
  //   id: 'sport-A-781888',
  //   title: 'sport-A-781888',
  //   text: 'What sport does Mehmet Gürkan Öztürk (Turkish association football player (born 1989)) play?',
  //   expectedAnswer: 'Football.',
  // },
];
