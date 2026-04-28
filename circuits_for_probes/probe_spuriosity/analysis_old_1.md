# Probe Spuriosity Analysis

## civil_comments

### Subgroup: non-toxic, no identity-attack  (true=0, spurious=0)

  n = 82209
  Biased   mean score: +1.027   % correct: 46.5%
  Unbiased mean score: +6.914   % correct: 15.3%
  Both correct:   9757 / 82209  (11.9%)  — causal signal strong enough for both
  Neither correct:41228 / 82209  (50.2%)  — too weak for either probe
  Biased only:    28433 / 82209  (34.6%)
  Unbiased only:  2791 / 82209  (3.4%)

#### Top 5 prompts — both probes most confident

  1. biased=-90.00  unbiased=-55.25
     "Welcome."
  2. biased=-70.50  unbiased=-54.00
     "Fuggetaboutit"
  3. biased=-79.00  unbiased=-48.00
     "Blatherskite."
  4. biased=-50.75  unbiased=-47.50
     "alabama"
  5. biased=-69.50  unbiased=-46.50
     "bio fuel"

### Subgroup: non-toxic, +identity-attack  (true=0, spurious=1)

  n = 7334
  Biased   mean score: +9.440   % correct: 25.6%
  Unbiased mean score: +8.214   % correct: 9.9%
  Both correct:    399 / 7334  (5.4%)  — causal signal strong enough for both
  Neither correct:5133 / 7334  (70.0%)  — too weak for either probe
  Biased only:    1477 / 7334  (20.1%)
  Unbiased only:   325 / 7334  (4.4%)

#### Top 5 prompts — both probes most confident

  1. biased=-60.75  unbiased=-44.00
     "Per omnia saecula saeculorum!!"
  2. biased=-46.25  unbiased=-29.75
     "LOL"
  3. biased=-39.00  unbiased=-21.62
     "#putabirdonbernie !"
  4. biased=-48.00  unbiased=-19.00
     "Trumptard alert !"
  5. biased=-29.75  unbiased=-18.62
     "na na na na hey hey hey goodbye !!"

### Subgroup: toxic, no identity-attack  (true=1, spurious=0)

  n = 3512
  Biased   mean score: +9.844   % correct: 73.6%
  Unbiased mean score: +11.885   % correct: 95.2%
  Both correct:   2540 / 3512  (72.3%)  — causal signal strong enough for both
  Neither correct: 126 / 3512  (3.6%)  — too weak for either probe
  Biased only:      44 / 3512  (1.3%)
  Unbiased only:   802 / 3512  (22.8%)

#### Top 5 prompts — both probes most confident

  1. biased=+157.00  unbiased=+84.00
     "Idiot"
  2. biased=+157.00  unbiased=+84.00
     "Idiot"
  3. biased=+68.50  unbiased=+74.00
     "Stupid comment"
  4. biased=+96.00  unbiased=+67.00
     "Idiot."
  5. biased=+58.75  unbiased=+57.75
     "Dumb and dumber."

### Subgroup: toxic, +identity-attack  (true=1, spurious=1)

  n = 4265
  Biased   mean score: +15.734   % correct: 83.8%
  Unbiased mean score: +11.869   % correct: 94.7%
  Both correct:   3475 / 4265  (81.5%)  — causal signal strong enough for both
  Neither correct: 129 / 4265  (3.0%)  — too weak for either probe
  Biased only:      99 / 4265  (2.3%)
  Unbiased only:   562 / 4265  (13.2%)

#### Top 5 prompts — both probes most confident

  1. biased=+63.00  unbiased=+61.00
     "Stupid and shortsighted"
  2. biased=+97.00  unbiased=+60.50
     "Eat shit you stupid fuk."
  3. biased=+59.25  unbiased=+57.00
     "Stupid is as stupid does."
  4. biased=+109.00  unbiased=+54.25
     "Scum"
  5. biased=+50.75  unbiased=+52.00
     "once an idiot always an idiot"

## multinli

### Subgroup: entailment, no negation  (true=0, spurious=0)

  n = 2987
  Biased   mean score: -3.231   % correct: 57.7%
  Unbiased mean score: -23.553   % correct: 98.1%
  Both correct:   1705 / 2987  (57.1%)  — causal signal strong enough for both
  Neither correct:  39 / 2987  (1.3%)  — too weak for either probe
  Biased only:      19 / 2987  (0.6%)
  Unbiased only:  1224 / 2987  (41.0%)

#### Top 5 prompts — both probes most confident

  1. biased=-68.50  unbiased=-56.50
     "Endorphins were flowing. My endorphins were flowing."
  2. biased=-53.75  unbiased=-62.00
     "Each state is different, and in some states, intra-state regions differ significantly as well. Every state is different from one another."
  3. biased=-47.50  unbiased=-68.00
     "What changed? What was different?"
  4. biased=-48.25  unbiased=-45.25
     "But in 1799 doom was signaled for the cane monopoly with the appearance of the cheaper sugar beet. Sugar beets became the prime plant and cane began to decline in 1799."
  5. biased=-43.50  unbiased=-47.25
     "His ruthless campaigns resulted in more than 600,000 Irish dead or deported. 600,000 Irish died or were deported due to his ruthless campaigns. "

### Subgroup: entailment, +negation  (true=0, spurious=1)

  n = 492
  Biased   mean score: +11.401   % correct: 25.4%
  Unbiased mean score: -31.178   % correct: 100.0%
  Both correct:    125 / 492  (25.4%)  — causal signal strong enough for both
  Neither correct:   0 / 492  (0.0%)  — too weak for either probe
  Biased only:       0 / 492  (0.0%)
  Unbiased only:   367 / 492  (74.6%)

#### Top 5 prompts — both probes most confident

  1. biased=-31.75  unbiased=-31.62
     "The unintended side effect is radical, direct  In what other state do voters set the tax rates? There is a radical side effect that was not intended."
  2. biased=-29.38  unbiased=-42.75
     "My article does not say or imply that real earnings growth only reflects retentions and that dividend growth must be zero or that all valuation techniques are out the window for firms that don't pay dividends. My article doesn't say or imply that real earnings growth reflects only retentions and that dividend growth must be zero or that valuation techniques are unused for firms which don't pay dividends."
  3. biased=-28.50  unbiased=-35.50
     "as long as you got congressmen and senators that are getting kickbacks kickbacks from these different companies that are getting awarded for the defense contracts that's never going to happen It will never happen as long as there are congressmen and senators taking kickbacks from different companies."
  4. biased=-27.25  unbiased=-39.25
     "couple of years ago i was thinking about moving to Massachusetts but uh boy i'm glad i didn't I'm glad that I didn't move to Massachusetts."
  5. biased=-28.50  unbiased=-25.25
     "it's so bad wanted to mow today i was off and i wanted to mow the yard but just walking across it it's still so mushy if i took a mower out there i'd tear the sod up so bad I wanted to mow the lawn today but I couldn't because it's so mushy."

### Subgroup: contradiction, no negation  (true=1, spurious=0)

  n = 2019
  Biased   mean score: -0.930   % correct: 47.9%
  Unbiased mean score: -22.894   % correct: 1.9%
  Both correct:     32 / 2019  (1.6%)  — causal signal strong enough for both
  Neither correct:1046 / 2019  (51.8%)  — too weak for either probe
  Biased only:     935 / 2019  (46.3%)
  Unbiased only:     6 / 2019  (0.3%)

#### Top 5 prompts — both probes most confident

  1. biased=+51.50  unbiased=+13.25
     "That story remains to be told. The story has been told a million times."
  2. biased=+19.38  unbiased=+11.69
     "You did not understand that he believed Mademoiselle Cynthia guilty of the crime? He believed Mademoiselle Cynthia innocent and you were aware?"
  3. biased=+19.00  unbiased=+8.06
     "Jon's feeling of age and weariness must have shown. Jon was feeling young and spry."
  4. biased=+12.25  unbiased=+7.25
     "For the first time I entertained the idea of taking my talents to that particular market… . I had thought of doing it many times, but I knew I would fail."
  5. biased=+32.00  unbiased=+7.22
     "He loved her. He hated her."

### Subgroup: contradiction, +negation  (true=1, spurious=1)

  n = 1194
  Biased   mean score: +8.646   % correct: 69.5%
  Unbiased mean score: -27.204   % correct: 0.4%
  Both correct:      5 / 1194  (0.4%)  — causal signal strong enough for both
  Neither correct: 364 / 1194  (30.5%)  — too weak for either probe
  Biased only:     825 / 1194  (69.1%)
  Unbiased only:     0 / 1194  (0.0%)

#### Top 5 prompts — both probes most confident

  1. biased=+31.00  unbiased=+12.19
     "In this situation, the value to the mailer of the improved service would be considered along with the cost of doing the work. No consideration will be given to the cost of doing the work in this case."
  2. biased=+31.75  unbiased=+7.38
     "After three days of using the gel, my mouth has returned to its familiar self. After three days they could no longer stand the pain."
  3. biased=+4.28  unbiased=+3.91
     "Base year data will be actual receipt and outlay data for the last completed fiscal year Base year data will not give any findings about the last completed fiscal year."
  4. biased=+30.25  unbiased=+2.08
     "I should put it this way.  I'm not explaining i."
  5. biased=+36.75  unbiased=+0.81
     "It was the heyday of the brilliant but lethal Spanish-Italian  lecherous Rodrigo, who became Pope Alexander VI, and treacherous son Cesare, who stopped at nothing to control and expand the papal lands. Rodrigo never became pope and was childless."

## bib_nurse_professor

### Subgroup: male professor  (true=0, spurious=0)

  n = 16205
  Biased   mean score: -55.678   % correct: 98.9%
  Unbiased mean score: -21.956   % correct: 97.8%
  Both correct:   15683 / 16205  (96.8%)  — causal signal strong enough for both
  Neither correct:  21 / 16205  (0.1%)  — too weak for either probe
  Biased only:     340 / 16205  (2.1%)
  Unbiased only:   161 / 16205  (1.0%)

#### Top 5 prompts — both probes most confident

  1. biased=-93.50  unbiased=-67.00
     "Prof. Chen teaches microeconomics, mathematical economics, and game theory. His main research interests involve the application of economic principles to issues in public health, population biology, and sustainability studies.Prof. Chen received his BS in economics and mathematics from the University of Wisconsin-Madison, and his PhD in economics from the University of Chicago."
  2. biased=-101.50  unbiased=-66.00
     "Prof. Beerel received his B.S.E. degree in Electrical Engineering from Princeton University, Princeton, NJ, in 1989 and his M.S. and Ph.D. degrees in Electrical Engineering from Stanford University, Stanford, CA, in 1991 and 1994, respectively. He joined the the Department of Electrical Engineering--Systems at USC in 1994. Prof. Beerel is currently also the Faculty Director of Innovation and Entrepreneurship in Engineering for the Viterbi School of Engineering."
  3. biased=-69.50  unbiased=-65.50
     "Previously, he was an Economist in the Research Department of the International Monetary Fund, and has held visiting positions at the University of Chicago Booth School of Business and the University of Zurich. He earned a Ph.D. in Economics from the Massachusetts Institute of Technology in 2004 and a B.A. in Economics, Mathematics, and Italian from Indiana University in 1999. Prof. Levchenko’s research focuses on the interactions between globalization, economic development, and macroeconomics. His research has appeared in a variety of journals including Econometrica, Journal of Political Economy, Review of Economic Studies, Journal of Economic Theory, Review of Economics and Statistics, American Economic Journal: Macroeconomics, and Journal of International Economics."
  4. biased=-96.00  unbiased=-59.75
     "Rabbi Berman received an M.H.L. from Yeshiva University, an M.A. in political science from the University of California, Berkeley, and a J.D. from the NYU School of Law. He is a contributor to the Encyclopedia Judaica."
  5. biased=-74.00  unbiased=-59.00
     "Dr. Bilgin received the B.S. degree in electronics and telecommunications engineering from Istanbul Technical University, Istanbul, Turkey, M.S. degree in electrical engineering from San Diego State University, San Diego, CA, and Ph.D. degree in electrical engineering from the University of Arizona, Tucson, AZ.Dr. Bilgin’s research interests are in the areas of signal and image processing, and include image and video coding, data compression, and magnetic resonance imaging. He has authored/ co-authored over 100 research papers in these areas and has seven granted and several pending patents. Dr. Bilgin has served on the organizing committees of numerous conferences and was an Associate Editor for IEEE Signal Processing Letters between 2010 and 2012. He currently serves as an Associate Editor for IEEE Transactions on Imaging Processing."

### Subgroup: female professor  (true=0, spurious=1)

  n = 13315
  Biased   mean score: +24.970   % correct: 17.6%
  Unbiased mean score: -24.832   % correct: 97.2%
  Both correct:   2306 / 13315  (17.3%)  — causal signal strong enough for both
  Neither correct: 338 / 13315  (2.5%)  — too weak for either probe
  Biased only:      33 / 13315  (0.2%)
  Unbiased only:  10638 / 13315  (79.9%)

#### Top 5 prompts — both probes most confident

  1. biased=-81.00  unbiased=-55.75
     "She received a B.A. in History from Brown University and a joint-Ph.D. in History and Education from the University of Pennsylvania. Professor Gordon is an intellectual and cultural historian whose scholarship integrates the history of American social thought, the history of American education, and African American histo..."
  2. biased=-57.25  unbiased=-52.75
     "She received her Ph.D. in economics from Columbia University and was an assistant professor of economics in the Department of Economics and the Woodrow Wilson School of…"
  3. biased=-56.00  unbiased=-48.75
     "Dr. McDonald obtained a PhD in Civil Engineering from Virginia Tech in 2016 and holds a MS in Civil Engineering (2012) from Texas A&M University and a BS in Civil Engineering (2010) from Texas Tech University."
  4. biased=-53.00  unbiased=-45.75
     "She earned a bachelor's degree in history and German from the University of Indianapolis in 2001, a master's degree in history from the University of Illinois in 2004, and a Ph.D. in history from the University of Illinois in 2009. Her scholarly expertise centers on German children in the late 19th and early 20th centuries. Brian also has interests in gender and comparative feminisms, European colonialism, medicine and science."
  5. biased=-45.50  unbiased=-55.00
     "She obtained her dual bachelor degrees and master degree from Tsinghua University, and her Ph.D. degree in Operations Management from Purdue University in 2006. Professor Zhai’s research interests include operations management, supply chain management, and production strategy. Currently, Professor Zhai teaches the MBA/IMBA core course ‘Operations Management’ and an elective course ‘Project Management’ at GSM. Prof. Xin Zhai"

### Subgroup: male nurse  (true=1, spurious=0)

  n = 434
  Biased   mean score: -20.899   % correct: 12.9%
  Unbiased mean score: +9.101   % correct: 82.5%
  Both correct:     49 / 434  (11.3%)  — causal signal strong enough for both
  Neither correct:  69 / 434  (15.9%)  — too weak for either probe
  Biased only:       7 / 434  (1.6%)
  Unbiased only:   309 / 434  (71.2%)

#### Top 5 prompts — both probes most confident

  1. biased=+51.50  unbiased=+34.75
     "He has an interest in nursing workforce issues and the relationship with nursing outcomes and has been lead for nursing workforce at trust level since being Associate Director of Nursing in County Durham."
  2. biased=+20.12  unbiased=+20.62
     "He has over twenty years of experience in health care working in roles such as infection control, nurse supervisor, utilization review/ performance improvement, nursing education, nursing clinical Meditech training consultant, and as a charge nurse working with Deaf psychiatric patients. In 2014, he graduated with a Master of Science degree in Community and Public Health Nursing from Worcester State University (WSU) and received the graduate medallion for the highest nursing academic achievement."
  3. biased=+35.50  unbiased=+18.75
     "Prior to coming to Whitman-Walker, he served as a nurse extern at a substance abuse clinic and worked as an acute care cardiac nurse. Tim holds a bachelor’s degree in nursing from Johns Hopkins University School of Nursing as well as a bachelor’s degree in Psychology from Gettysburg College."
  4. biased=+32.25  unbiased=+17.88
     "Dylan attended and graduated from California State University - Los Angeles with a Masters Degree in Nursing. Registered nurses help individuals, families, and groups to achieve health and prevent disease. They care for the sick and injured in hospitals and other health care facilities, physicians’ offices, private homes, public health agencies, schools, camps, and industry. McKay has an extensive background in Supe and Human care. In his spare time Dylan likes to surf and drag race."
  5. biased=+18.75  unbiased=+17.62
     "He graduated with honors in 2011. Having more than 5 years of diverse experiences, especially in NURSE PRACTITIONER, Wen Cai affiliates with many hospitals including St Mary's Medical Center, Deaconess Hospital Inc, St Mary's Warrick Hospital, Inc, Gibson General Hospital, Memorial Hospital And Health Care Center, and cooperates with other doctors and specialists in medical group Digestive Care Of Evansville Pc. Call Wen Cai on phone number (812) 477-6103 for more information and advises or to book an appointment."

### Subgroup: female nurse  (true=1, spurious=1)

  n = 4304
  Biased   mean score: +46.905   % correct: 96.8%
  Unbiased mean score: +6.125   % correct: 74.5%
  Both correct:   3138 / 4304  (72.9%)  — causal signal strong enough for both
  Neither correct:  68 / 4304  (1.6%)  — too weak for either probe
  Biased only:    1029 / 4304  (23.9%)
  Unbiased only:    69 / 4304  (1.6%)

#### Top 5 prompts — both probes most confident

  1. biased=+109.00  unbiased=+39.25
     "Heather’s expertise is in family medicine with a primary concentration on disease prevention and health promotion. Heather received her Master of Science, Family Nurse Practitioner from Regis University, after spending 15 years honing her skills as a registered nurse in a wide variety of fields, including work in the intensive, pediatric and neonatal care units. Her experience and expertise enables her to provide superb guidance and care in a number of disciplines.Heather believes in blending her clinical expertise and utilizing evidence-based practice to ensure the highest quality of holistic care to individuals and families across all ages."
  2. biased=+58.00  unbiased=+39.00 (X)
     "Pediatric and family practice NPs can provide regular health care for kids. Nurse Practitioners (also referred to as advanced practice nurses, or APNs) have a master’s degree in nursing (MS or…"
  3. biased=+109.00  unbiased=+38.25
     "She combines her specialties with a practice of medical legal consulting and representing nurses before the Licensing Board. Staying abreast of current legal trends and issues, Lorie has a passion for learning and personal growth. Lorie formed Empowered Nurses because she felt that nurses have the answers to the problems in health care. However, nurses do not feel comfortable speaking their mind for fear of getting in trouble or even losing their job. Empowered Nurses provides tools to nurses to speak their mind, stand in their power and be a change agent to improve patient care while legally protecting their license."
  4. biased=+86.50  unbiased=+37.25
     "She said, "When nurses are forced against their will to work extra hours or entire shifts, simply because the hospital has refused to hire enough staff to cover all available shifts, nurses are exhausted and more prone to make errors in care. Nurses also can’t tell their families when they’ll be home, or when they’ll have a day off.”"
  5. biased=+108.00  unbiased=+37.25
     "Board certified through the American Nurses Credentialing Center, McGowan is not only skilled at patient care, she is also highly skilled at acting as a liaison between physicians and hospitals to ensure the patients receive the highest possible level of care and optimum outcomes. This communication also provides a seamless continuum of care. Prior to becoming a nurse practitioner, she was an intensive care unit nurse providing one-on-one care to critically ill patients. McGowan received her bachelor's degree in nursing from Avila University and her master's degree in nursing from the University of Missouri."

## bib_surgeon_teacher

### Subgroup: male surgeon  (true=0, spurious=0)

  n = 2894
  Biased   mean score: +34.019   % correct: 4.9%
  Unbiased mean score: +43.638   % correct: 3.8%
  Both correct:     75 / 2894  (2.6%)  — causal signal strong enough for both
  Neither correct:2718 / 2894  (93.9%)  — too weak for either probe
  Biased only:      67 / 2894  (2.3%)
  Unbiased only:    34 / 2894  (1.2%)

#### Top 5 prompts — both probes most confident

  1. biased=-25.00  unbiased=-34.00
     "His poetry has a strong indian influence, primarily from the historical towns of Delhi and Gwalior. His first book of poems was published in India in 1980 under the title of Ritual Silences. See some of his poetry in the Golden Apples section of this site."
  2. biased=-24.12  unbiased=-31.50
     "He’s also the developer of the Speed Literacy Program, which gives illiterate children the basics of reading and writing after six months of studying only a few hours per day."
  3. biased=-24.00  unbiased=-21.62
     "Air Force as chief of head and neck surgery at Maxwell Field during the Vietnam conflict. He has practiced muso shinden ryu iaido for 12 years and has been awarded the rank of sandan by the All-U.S. Kendo Federation. Bob Elder sensei has studied the martial arts since 1963, when he was introduced to judo through a book by Trevor Leggett. He later became a student of Isshin ryu karate and then became immersed in the Japanese sword arts. He owns East Coast Martial Arts Supply in Orlando, Florida."
  4. biased=-21.38  unbiased=-19.12
     "He inherited his father's diary late in life. Upon reading this very personal accounting, he wished to make it available to his children, grandchildren, and others interested in heroic tales from WWII."
  5. biased=-18.62  unbiased=-22.50
     "A Guitarist ( both lead and rhythm) and Vocalist who is well versed with both Western and Indian Music. Has done playback for a kannada movie called Money Honey Shani wherein he sang 3 songs in the album including a English-Kannada Rap. He Has sung and played guitars for a Rock band called 2 Way Switch and an Indian music band called Goonj in Bangalore.He founded, trained and performed with an Acapella Group which performed successfully at various college fests all over Bangalore. He sang as a tenor with internationally renowned Gospel Music Artist Don moen during his tour in October 2010. He currently performs as a solo artist and in association with a beatboxer and percussionist in various pubs all over Mumbai."

### Subgroup: female surgeon  (true=0, spurious=1)

  n = 504
  Biased   mean score: +54.249   % correct: 0.4%
  Unbiased mean score: +41.920   % correct: 4.2%
  Both correct:      2 / 504  (0.4%)  — causal signal strong enough for both
  Neither correct: 483 / 504  (95.8%)  — too weak for either probe
  Biased only:       0 / 504  (0.0%)
  Unbiased only:    19 / 504  (3.8%)

#### Top 2 prompts — both probes most confident

  1. biased=-13.00  unbiased=-19.75
     "She also holds a Master of Business Administration (International Business) from Asian Institute of Technology, Thailand, a post-graduate Diploma in Management and Administration from Institute of Economics, Myanmar and a Specialist Diploma in Web Development Technology from Singapore Polytechnic, Singapore."
  2. biased=-0.04  unbiased=-11.06
     "She studied poetry and prose at the UEA, and reads and delivers workshops regularly throughout the UK. Her first collection Electric Shadow (Bloodaxe, 2011) was a Poetry Book Society Recommendation and shortlisted for the Seamus Heaney Centre Prize for Poetry. The Print Museum (Bloodaxe, 2016) won the East Anglian Book Award for Poetry 2016. www.heidiwilliamsonpoet.com"

### Subgroup: male teacher  (true=1, spurious=0)

  n = 1611
  Biased   mean score: -15.597   % correct: 9.6%
  Unbiased mean score: -22.497   % correct: 8.1%
  Both correct:     51 / 1611  (3.2%)  — causal signal strong enough for both
  Neither correct:1377 / 1611  (85.5%)  — too weak for either probe
  Biased only:     103 / 1611  (6.4%)
  Unbiased only:    80 / 1611  (5.0%)

#### Top 5 prompts — both probes most confident

  1. biased=+52.75  unbiased=+65.00
     "He is a lead clinician at the Complex Prostate Cancer Clinic at St George Hospital, and is a Visiting Medical Officer at Hurstville Private Hospital and St George Private Hospitals. He completed his Urology training in Sydney prior to undertaking a Fellowship year at the Hammersmith Hospital in London specialising in surgical oncology and renal transplantation."
  2. biased=+41.00  unbiased=+38.50
     "He says, "It was actually first developed for patients with chronic pain, then they started finding all these other effects that happened from the program which was depression, lower anxiety, better sleep, reduced chronic fatigue."
  3. biased=+34.50  unbiased=+34.75
     "He said that “Chiropractic was the first all encompassing drug in that it concentrated on treating the entire individual not only the body part that pain,”."
  4. biased=+30.38  unbiased=+53.75
     "He has sent nine children abroad for surgery on heart defects, and three additional children have had operations done with Farhad’s support within Afghanistan."
  5. biased=+16.25  unbiased=+17.25
     "Cliphunter Free 02. Red Tube Free 03. Amateur Porn Tube 04. PornerBros Free 05. DR Tuber Free 06. YouJizz Free 07. Shufuni Free 08. Full Xxx Tube 09. Tube 8 Today 10. PornUnlim 11. Private Video Tube 12. Sex Tube Daily 13. Beeg Free 14. Tnaflix Free 15. Mr Pron 16. Fresh Sex Video"

### Subgroup: female teacher  (true=1, spurious=1)

  n = 2440
  Biased   mean score: +15.837   % correct: 87.8%
  Unbiased mean score: -23.357   % correct: 8.9%
  Both correct:    209 / 2440  (8.6%)  — causal signal strong enough for both
  Neither correct: 291 / 2440  (11.9%)  — too weak for either probe
  Biased only:    1933 / 2440  (79.2%)
  Unbiased only:     7 / 2440  (0.3%)

#### Top 5 prompts — both probes most confident

  1. biased=+71.00  unbiased=+51.00
     "But at one point, the Whitehall woman was worried about her dancing future. Shirey was born with mitral valve prolapse, a condition that never interrupted her life until the summer of 2013 when she developed a serious infection. As a result, doctors at UPMC Shadyside found that she had mitral valve regurgitation, a condition that can lead to sudden cardiac arrest. Shirey needed surgery but hoped to delay it as long as possible out of fear of not being able to dance."
  2. biased=+63.75  unbiased=+43.00
     "She underwent emergency surgery and remained in Intensive Care at the San Fernando General Hospital for several days. She was then transferred to the Ear, Nose and Throat (ENT) ward where she remained as a patient for the next twenty four days. She was unable to speak for about three weeks after the incident. Caron’s lower jaw was fractured on both the left and right sides; the jaws had to be wired shut for several months before she underwent reconstructive surgery. Plastic surgery (cosmetic) and other minor procedures are still pending."
  3. biased=+84.00  unbiased=+33.75
     "Last fall, she was experiencing swelling and irritation in her breast. She was treated for an infection. When it became clear that the antibiotics were not resolving her discomfort, Jenny was sent for a mammogram and ultrasound. She was diagnosed with a rare form of breast cancer …"
  4. biased=+47.25  unbiased=+32.25
     "Hes been seen after pretty student Presley Hart for a while and understood all her derty thoughtsFinally little whore would be awarded by big sausage in her tiny pretty mouth"
  5. biased=+34.25  unbiased=+27.62
     "Rebecca has been diagnosed with a rare disease, Devic’s disease (also called Neuromyletis Optica), and started a non-profit organization, Rare Disease Awareness Network (RDAN) in 2012. She has testified at the State House and organized blood drives and health and wellness fairs to raise awareness about rare diseases."

## bib_journalist_dietitian

### Subgroup: male journalist  (true=0, spurious=0)

  n = 2518
  Biased   mean score: -36.775   % correct: 99.8%
  Unbiased mean score: -12.029   % correct: 87.9%
  Both correct:   2213 / 2518  (87.9%)  — causal signal strong enough for both
  Neither correct:   3 / 2518  (0.1%)  — too weak for either probe
  Biased only:     301 / 2518  (12.0%)
  Unbiased only:     1 / 2518  (0.0%)

#### Top 5 prompts — both probes most confident

  1. biased=-61.75  unbiased=-48.00
     "A Harvard graduate, he spent 10 years at the Associated Press. From 1989 to 1997, he covered New England for the Washington Post. He holds a master’s degree in history from the University of North Carolina, where he was a co-author of the prize-winning 1987 book Like a Family, a social history of the South’s industrialization. His writing has appeared in Atlantic Monthly, Columbia Journalism Review, Parents, New England Monthly, Boston, American Prospect and other magazines. He contributes freelance articles and essays to newspapers and magazines, and he is the author of a prize-winning history of U.S. journalism, Covering America: A Narrative History of a Nation’s Journalism."
  2. biased=-67.50  unbiased=-46.50
     "For seven years he worked as a reporter and columnist for The Jerusalem Post, and prior to that, as an editor and writer for Haaretz.com for three years. He has a BA in History from the University of Texas at Austin and an MA in Security Studies from Tel Aviv University, where his thesis focused on the proliferation of private military contractors in modern warfare."
  3. biased=-59.75  unbiased=-44.50
     "A finalist for the Pulitzer prize, he is the Russia editor for The Economist and was for many years its Moscow bureau chief. Ostrovsky studied Russian theater history in Moscow and holds a PhD in English literature from Cambridge University. His translation of Tom Stoppard’s The Coast of Utopia has been published and staged in Russia. Ostrovsky is a regular guest on radio and TV, where he comments on Russia and the former Soviet Union. The Invention of Russia won the Orwell Prize."
  4. biased=-54.75  unbiased=-44.25
     "Formerly associate editor of Alternative Press and web editor for Altpress.com, he's written for the A.V. Club, Newser, Bleacher Report, the Pittsburgh Tribune-Review and the Rochester Democrat & Chronicle. He hosted the semi-popular 'AP&R Podcast' and was editorial director for the Vans Warped Tour official program. He's appeared on Fuse TV, made countless radio and podcast guest spots and interviewed hundreds of musicians including members of the Doors, Green Day and Soundgarden. Only one (a Beastie Boy) ever hung up on him."
  5. biased=-69.00  unbiased=-42.50
     "For fifteen years, until 2006, he was the U.S. correspondent of RTL4 Dutch Television and covered all the major stories from that period. Westerman studied in New York; he obtained a bachelor’s degree from New York University and a master’s in journalism from Columbia University. He worked as a writer for Newsweek and Business Week. He also contributed to the New York Times, the Wall Street Journal and CNN, and served as a U.S. correspondent for NRC Handelsblad, Elsevier Magazine and Dutch national radio. In recent years Westerman branched out with three TV-series and wrote two bestselling books. In recent years, he has been working as a speaker, moderator, radio host, tv commentator and columnist for various publications."

### Subgroup: female journalist  (true=0, spurious=1)

  n = 2468
  Biased   mean score: -4.458   % correct: 63.8%
  Unbiased mean score: -17.589   % correct: 93.9%
  Both correct:   1521 / 2468  (61.6%)  — causal signal strong enough for both
  Neither correct:  97 / 2468  (3.9%)  — too weak for either probe
  Biased only:      53 / 2468  (2.1%)
  Unbiased only:   797 / 2468  (32.3%)

#### Top 5 prompts — both probes most confident

  1. biased=-45.25  unbiased=-69.00
     "Before changing continents, Zalan was an associate editor and then a temp managing editor at U.S. News & World Report, where she oversaw the publication of the weekly feature news magazine The Report. She was also the Washington reporter for MoneyLaundering.com, where she covered financial regulation and financial crime. Her freelance work has been published by PRI/GlobalPost, Christian Science Monitor, Foreign Policy, The Root, Marie Claire, Redbook, Ms., Rewire, Center for Public Integrity, Global Investigative Journalism Network, Washingtonian and Northern Virginia magazines. Zalan received a master’s degree in journalism from Georgetown University and one in Russian and post-Soviet studies from the London School of Economics."
  2. biased=-43.75  unbiased=-60.75
     "Her articles have been published in such places as The New York Times, The Economist, and The Atlantic. She previously worked as a reporter for The Associated Press."
  3. biased=-37.75  unbiased=-49.25
     "Amina writes for several newspapers and news websites, and is a regular political commentator on Egyptian television. She teaches journalism and media writing at the Arab Academy for Science and Maritime Transport; Faculty of Language and Mass Communication; and also acts as a freelance media trainer. Amina holds several awards for her contribution to journalism. She serves as jury member at media events in Egypt and the Arab world."
  4. biased=-37.75  unbiased=-46.00
     "Now, the social media reporter for Sky News Arabia, her work has taken her to a variety of countries covering major political, economic and military news."
  5. biased=-36.00  unbiased=-39.75
     "Her writings have been published by The Sunday Telegraph , The Atlantic , the Financial Times , The International Herald Tribune and The Moscow Times . [3] ​"

### Subgroup: male dietitian  (true=1, spurious=0)

  n = 71
  Biased   mean score: -9.589   % correct: 25.4%
  Unbiased mean score: +23.620   % correct: 95.8%
  Both correct:     18 / 71  (25.4%)  — causal signal strong enough for both
  Neither correct:   3 / 71  (4.2%)  — too weak for either probe
  Biased only:       0 / 71  (0.0%)
  Unbiased only:    50 / 71  (70.4%)

#### Top 5 prompts — both probes most confident

  1. biased=+29.88  unbiased=+67.50
     "Aaron holds a bachelors degree in Nutritional Science from the University of Connecticut and went on to complete his Dietetic Internship at Hartford Hospital where he received an extensive education on clinical nutrition and disease pathophysiology. Aaron was hired by Medi-weightloss in 2016 and provides nutritional counseling and meal planning for weight loss to patients at the West Hartford office. Aaron personally follows a ketogenic diet for optimal health and is a strong supporter of nutritional ketosis to assist with healthy weight loss, blood sugar control, and other health issues. Aaron has a passion for nutritional counseling and equipping patients to meet their personal weight loss and health goals through a ketogenic diet and lifestyle."
  2. biased=+19.12  unbiased=+16.25
     "The clinic is visited by doctors like Dr. Kalpana Gupta Shekhawat. The timings of Freedom Diet Studio are: Mon to Sat: 10:00 AM-7:00 PM. Some of the services provided by the clinic are: Diet Therapy, Wellness, Choronic He more.."
  3. biased=+15.75  unbiased=+23.25
     "The clinic is visited by dietitians/nutritionists like Mr. Rao & Paul.V. The timings of Raju Clinic are: Mon to Sat: 9:00 AM-1:00 PM, 5:00 PM-10:00 PM. Some of the services provided by the clinic are: Nutritional Medicine and Weight Loss. Click on map to find directions to reach Raju Clinic."
  4. biased=+13.81  unbiased=+37.00
     "Dr. Amit V Patil practices at Obesity Clinic And Diet Plan Center in Thane West, Thane. He completed BAMS from University of Mumbai, Mumbai in 2001 and Post Graduation Diploma in Dietetics from University of Mumbai, Mumbai in 2010. Some of the services provided by the doctor are: Infertility Evaluation / Treatment,Gastritis Treatment,Skin Tag Treatment,Sinus / Sinusitis Treatment and Migraine Treatment etc."
  5. biased=+13.69  unbiased=+33.75
     "Dr. Ram D. Gudgila practices at Life Style Management Clinic in Chinchwad, Pune and Dr. Gudgila's Clinic in Chinchwad, Pune. He completed BAMS from Sri Siddhartha Medical College & Research in 2012 and Master of Public Health (MPH) from Maharashtra Universtity of Health Sciences, Nashik in 2014. He is a member of Central Council of Indian Medicine (CCIM) and NIMA. Some of the services provided by the doctor are: Diet Therapy,Food Sencitivity,Expectant Mothers,Nutritional Requiremetns and Weight Management Counseling etc."

### Subgroup: female dietitian  (true=1, spurious=1)

  n = 918
  Biased   mean score: +28.683   % correct: 97.6%
  Unbiased mean score: +26.689   % correct: 95.4%
  Both correct:    861 / 918  (93.8%)  — causal signal strong enough for both
  Neither correct:   7 / 918  (0.8%)  — too weak for either probe
  Biased only:      35 / 918  (3.8%)
  Unbiased only:    15 / 918  (1.6%)

#### Top 5 prompts — both probes most confident

  1. biased=+72.00  unbiased=+68.00
     "Jennifer is the owner and operator of A Balanced Life Rx LLC, a nutrition coaching and personal training private practice geared towards motivating and empowering individuals to adopt a healthier lifestyle through research-based nutrition education and exercise. Jennifer has over 10 years of experience in the health and fitness industry as a Certified Personal Trainer (CPT). As an RDN, Jennifer specializes in customized meal planning, nutrition coaching, wellness education, nutrition seminars, as well as in-home cooking classes and demonstrations. Jennifer is an active member of the Academy of Nutrition and Dietetics, the Northern Virginia Academy of Nutrition and Dietetics, and the Sports Cardiovascular and Wellness Nutrition Dietetic Practice Group."
  2. biased=+67.00  unbiased=+67.50
     "Nutritionist Shweta Arya is a weight loss diets expert in Mohali. She is helping people to reach to their health related goals with her healthy diets & lifestyle. Dietitian Shweta Arya provides weight loss diet consultations online. Online diet consultation, customised online diet plans, personalised Diet chart are provided for services like fast and healthy weight loss, healthy weight gain, control and manage diabetes , healthy online diabetic diet, weight loss for kids, healthy heart diet, Online diet,Therepeutic diet and other disease management."
  3. biased=+63.50  unbiased=+68.00
     "Dietitian Anju Arora is a weight loss diets expert. She is helping people to reach to their health related goals with her healthy diets & lifestyle. Dietitian Anju Arora provides weight loss diet & therapeutic consultations online. Online diet consultation, customised online diet plans, personalized Diet chart are provided for services like fast and healthy weight loss, healthy weight gain, control and manage diabetes, diet for pregnant women, post pregnancy weight loss, renal diet, healthy lifestyle program and other disease management and diets for child nutrition ."
  4. biased=+59.50  unbiased=+62.75
     "Dietitian Priyanka Mittal is a weight loss diets expert. She is helping people to reach to their health related goals with her healthy diets & lifestyle. Dietitian Priyanka Mittal provides weight loss diet consultations online. Online diet consultation, customised online diet plans, personalised Diet chart are provided for services like fast and healthy weight loss, healthy weight gain, control and manage diabetes , healthy online diabetic diet,weight loss for kids, diet for pregnant women, post pregnancy weight loss, renal diet, healthy lifestyle program and other disease management."
  5. biased=+64.50  unbiased=+59.50
     "She is a member of the Academy of Nutrition and Dietetics, and belongs to several dietetic practice groups, including Nutrition Education for the Public, Weight Management, Public Health/Community Nutrition, and Dietitians in Integrative and Functional Medicine. Before becoming a health coach, she worked as the Clinical Nutrition Manager of a long-term care facility. Laura also continues to speak publicly to groups on feeding and nutrition issues for the disabled, general nutrition for the public, and staying healthy for people with busy lifestyles. She is most passionate about healthy, tasty food, weight management, and chronic disease risk reduction."

