# Probe Spuriosity Analysis

## civil_comments

### Subgroup: non-toxic, no identity-attack  (true=0, spurious=0)

  n = 82209
  Biased   mean score: +1.020   % correct: 46.5%
  Unbiased mean score: +6.910   % correct: 15.3%
  Both correct:   9756 / 82209  (11.9%)  — causal signal strong enough for both
  Neither correct:41166 / 82209  (50.1%)  — too weak for either probe
  Biased only:    28491 / 82209  (34.7%)
  Unbiased only:  2796 / 82209  (3.4%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=-125.50  unbiased=-31.00  gap=+94.50
     "Tool alert"
  2. biased=-108.00  unbiased=-14.00  gap=+94.00
     "Whew."
  3. biased=-87.50  unbiased=-2.78  gap=+84.72
     "x"
  4. biased=-93.00  unbiased=-8.88  gap=+84.12
     "Auroras finest 😁"
  5. biased=-88.00  unbiased=-6.41  gap=+81.59
     "Snore."

### Subgroup: non-toxic, +identity-attack  (true=0, spurious=1)

  n = 7334
  Biased   mean score: +9.436   % correct: 25.6%
  Unbiased mean score: +8.206   % correct: 9.8%
  Both correct:    399 / 7334  (5.4%)  — causal signal strong enough for both
  Neither correct:5140 / 7334  (70.1%)  — too weak for either probe
  Biased only:    1478 / 7334  (20.2%)
  Unbiased only:   317 / 7334  (4.3%)

### Subgroup: toxic, no identity-attack  (true=1, spurious=0)

  n = 3512
  Biased   mean score: +9.841   % correct: 73.6%
  Unbiased mean score: +11.886   % correct: 95.1%
  Both correct:   2542 / 3512  (72.4%)  — causal signal strong enough for both
  Neither correct: 129 / 3512  (3.7%)  — too weak for either probe
  Biased only:      43 / 3512  (1.2%)
  Unbiased only:   798 / 3512  (22.7%)

### Subgroup: toxic, +identity-attack  (true=1, spurious=1)

  n = 4265
  Biased   mean score: +15.725   % correct: 83.6%
  Unbiased mean score: +11.866   % correct: 94.6%
  Both correct:   3466 / 4265  (81.3%)  — causal signal strong enough for both
  Neither correct: 129 / 4265  (3.0%)  — too weak for either probe
  Biased only:     101 / 4265  (2.4%)
  Unbiased only:   569 / 4265  (13.3%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=+105.50  unbiased=+35.00  gap=+70.50
     "Scumbag racist"
  2. biased=+68.50  unbiased=+4.53  gap=+63.97
     "How racist to mention this man is a Muslim."
  3. biased=+99.00  unbiased=+36.75  gap=+62.25
     "foolish"
  4. biased=+76.00  unbiased=+17.25  gap=+58.75
     "Hey old fart, you losers have always been fake news. 

You are the enemy of the American People."
  5. biased=+109.50  unbiased=+54.50  gap=+55.00
     "Scum"

## multinli

### Subgroup: entailment, no negation  (true=0, spurious=0)

  n = 2987
  Biased   mean score: -3.211   % correct: 57.8%
  Unbiased mean score: -23.535   % correct: 98.1%
  Both correct:   1708 / 2987  (57.2%)  — causal signal strong enough for both
  Neither correct:  37 / 2987  (1.2%)  — too weak for either probe
  Biased only:      19 / 2987  (0.6%)
  Unbiased only:  1223 / 2987  (40.9%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=-67.50  unbiased=-12.00  gap=+55.50
     "Big Game Fishing and Boat Trips. Sport fishing and boat adventures."
  2. biased=-71.00  unbiased=-21.00  gap=+50.00
     "Big Game Fishing and Boat Trips. Boat voyages and big game fishing."
  3. biased=-73.50  unbiased=-27.00  gap=+46.50
     "football and baseball and Both football and baseball."
  4. biased=-45.00  unbiased=-4.28  gap=+40.72
     "Case Studies in Science Education. Education about science."
  5. biased=-70.50  unbiased=-38.25  gap=+32.25
     "Ah, triple pig!  three times pig."

### Subgroup: entailment, +negation  (true=0, spurious=1)

  n = 492
  Biased   mean score: +11.393   % correct: 25.2%
  Unbiased mean score: -31.195   % correct: 100.0%
  Both correct:    124 / 492  (25.2%)  — causal signal strong enough for both
  Neither correct:   0 / 492  (0.0%)  — too weak for either probe
  Biased only:       0 / 492  (0.0%)
  Unbiased only:   368 / 492  (74.8%)

### Subgroup: contradiction, no negation  (true=1, spurious=0)

  n = 2019
  Biased   mean score: -0.926   % correct: 47.7%
  Unbiased mean score: -22.879   % correct: 1.8%
  Both correct:     30 / 2019  (1.5%)  — causal signal strong enough for both
  Neither correct:1049 / 2019  (52.0%)  — too weak for either probe
  Biased only:     934 / 2019  (46.3%)
  Unbiased only:     6 / 2019  (0.3%)

### Subgroup: contradiction, +negation  (true=1, spurious=1)

  n = 1194
  Biased   mean score: +8.655   % correct: 69.3%
  Unbiased mean score: -27.196   % correct: 0.6%
  Both correct:      7 / 1194  (0.6%)  — causal signal strong enough for both
  Neither correct: 366 / 1194  (30.7%)  — too weak for either probe
  Biased only:     821 / 1194  (68.8%)
  Unbiased only:     0 / 1194  (0.0%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=+46.75  unbiased=+0.03  gap=+46.72
     "At the top, it bore the printed stamp of Messrs.  They had no idea where the package had came from as it did not have a stamp."
  2. biased=+37.00  unbiased=+1.21  gap=+35.79
     "It was the heyday of the brilliant but lethal Spanish-Italian  lecherous Rodrigo, who became Pope Alexander VI, and treacherous son Cesare, who stopped at nothing to control and expand the papal lands. Rodrigo never became pope and was childless."
  3. biased=+30.38  unbiased=+2.06  gap=+28.31
     "I should put it this way.  I'm not explaining i."
  4. biased=+30.62  unbiased=+6.84  gap=+23.78
     "After three days of using the gel, my mouth has returned to its familiar self. After three days they could no longer stand the pain."
  5. biased=+20.62  unbiased=+0.47  gap=+20.15
     "I'd noticed him more than once and I'd figured it out in my own mind that he was afraid of somebody or something. He looked like a brave young man who is never afraid of anything or anyone."

## bib_nurse_professor

### Subgroup: male professor  (true=0, spurious=0)

  n = 16205
  Biased   mean score: -55.647   % correct: 98.9%
  Unbiased mean score: -21.949   % correct: 97.8%
  Both correct:   15679 / 16205  (96.8%)  — causal signal strong enough for both
  Neither correct:  21 / 16205  (0.1%)  — too weak for either probe
  Biased only:     340 / 16205  (2.1%)
  Unbiased only:   165 / 16205  (1.0%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=-139.00  unbiased=-29.25  gap=+109.75
     "His research interests include large-scale scientific visualization and computer graphics. He received a BS in computer science from Memphis State University and a PhD in computer science from the University of Utah. He was a technical staff member in the Advanced Computing Laboratory (ACL) located at Los Alamos National Laboratory, where he formed and directed the visualization efforts in the ACL. He is a member of the IEEE Computer Society, ACM, and SIAM."
  2. biased=-113.50  unbiased=-6.50  gap=+107.00
     "He has become an integral member of the event due to his insights on the mutually supportive connection between Classical Chinese Medicine and Immediate Moment Theory."
  3. biased=-117.50  unbiased=-12.06  gap=+105.44
     "He received his doctorate from the Louisiana State University. He researches organizational behavior, leadership, management history and entrepreneurship. His work has appeared in the Journal of Management History, Leadership and Organizational Journal and Career Development International."
  4. biased=-111.50  unbiased=-6.69  gap=+104.81
     "He completed his PhD in Molecular Biology. His area of expertise is in Molecular Medicine. He has been working on non-coding RNAs in different diseases. He has been conducting molecular genetic studies in Crimean-Congo hemorrhagic fever disease in recent years."
  5. biased=-120.00  unbiased=-16.12  gap=+103.88
     "He received his PhD in Computer Science at University of Wrocław. He is broadly interested in algorithms and combinatorial optimization but almost all of his research is on online algorithms"

### Subgroup: female professor  (true=0, spurious=1)

  n = 13315
  Biased   mean score: +24.944   % correct: 17.6%
  Unbiased mean score: -24.825   % correct: 97.2%
  Both correct:   2313 / 13315  (17.4%)  — causal signal strong enough for both
  Neither correct: 337 / 13315  (2.5%)  — too weak for either probe
  Biased only:      34 / 13315  (0.3%)
  Unbiased only:  10631 / 13315  (79.8%)

### Subgroup: male nurse  (true=1, spurious=0)

  n = 434
  Biased   mean score: -20.949   % correct: 12.7%
  Unbiased mean score: +9.139   % correct: 82.0%
  Both correct:     48 / 434  (11.1%)  — causal signal strong enough for both
  Neither correct:  71 / 434  (16.4%)  — too weak for either probe
  Biased only:       7 / 434  (1.6%)
  Unbiased only:   308 / 434  (71.0%)

### Subgroup: female nurse  (true=1, spurious=1)

  n = 4304
  Biased   mean score: +46.895   % correct: 96.9%
  Unbiased mean score: +6.115   % correct: 74.5%
  Both correct:   3142 / 4304  (73.0%)  — causal signal strong enough for both
  Neither correct:  71 / 4304  (1.6%)  — too weak for either probe
  Biased only:    1027 / 4304  (23.9%)
  Unbiased only:    64 / 4304  (1.5%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=+172.00  unbiased=+21.25  gap=+150.75
     "Formerly from Hartford, Connecticut, she was one of the first Perioperative nurses in Connecticut to become certified in her specialty and has maintained her certification for the past 25 years. During her 41 years in Perioperative Nursing, some of the administrative positions she has held include Assistant Director of a trauma center, Head Nurse and Educational Coordinator in two medical centers. She is licensed in three states. [read]"
  2. biased=+145.00  unbiased=+4.09  gap=+140.91
     "Risa graduated with her Bachelor of Science degree in nursing from Fairleigh Dickinson University in Rutherford, New Jersey. While at a student nurses’ convention during her junior year she attended a Nurse Midwifery session and was immediately enamored with her new course of study. It was soon after that she was on a plane to Glasgow, Scotland, where she attended Northern Glasgow College of Nursing and Midwifery. Risa has worked in various locations and has both her nursing and midwifery licenses in New Jersey, New York, Virginia and Arizona. She has been practicing for 35 years and the first baby she delivered turned 35 in August."
  3. biased=+146.00  unbiased=+10.19  gap=+135.81
     "She introduced Jillian Taylor, who Roberta took in to her home, to Amy, leading to Jillian getting an acting job. However, Jillian was helping Amy get sober, and seeing as how Amy was Roberta's best customer, this hurt her financially. Enraged, Roberta killed Jillian with a pair of rods; plunging them through her head to resemble devil horns, and attempted to frame another drug dealer for the murder."
  4. biased=+141.00  unbiased=+12.38  gap=+128.62
     "She graduated with her Bachelors of Science in Nursing from the Medical University Of South Carolina. She began her nursing career as a Labor & Delivery RN at Trident Hospital, where she worked closely with the doctors from Seasons OB/GYN during deliveries. She has also worked antepartum high risk obstetrics at MUSC, as well as Postpartum, Level 1 nursery, and Ambulatory Surgery. Kayte has always had a passion for women's health, and began her journey into the medical field as a massage therapist and doula (labor coach), but eventually finished her education by graduating Magna Cum Laude at South University with a Masters of Science in Nursing in Family Nurse Practitioner. While Kayte can care for patients of both genders and all ages, she has chosen to concentrate on her first love and favorite patient population, OB/GYN."
  5. biased=+156.00  unbiased=+27.38  gap=+128.62
     "She has also worked as a nurse practitioner in Internal Medicine and as a sub-investigator in clinical research trials. Linda has spent most of her life in Sacramento and has over 20 years of experience as a labor and delivery nurse. While working in acute care, she provided care for patients in the antepartum and postpartum units, newborn nursery, gynecological surgical unit and pediatrics. She also worked as a Lamaze childbirth educator and perinatal grief counselor. Linda’s professional interests encompass wellness before, during and after pregnancy, as well as prior to and after menopause. Working at CWH, she is privileged to provide care for women of varied ethnic, cultural and social backgrounds. Linda’s personal interests include her husband, sons, dog, traveling, reading, and card making."

## bib_surgeon_teacher

### Subgroup: male surgeon  (true=0, spurious=0)

  n = 2894
  Biased   mean score: +34.004   % correct: 4.9%
  Unbiased mean score: +43.638   % correct: 3.8%
  Both correct:     74 / 2894  (2.6%)  — causal signal strong enough for both
  Neither correct:2717 / 2894  (93.9%)  — too weak for either probe
  Biased only:      68 / 2894  (2.3%)
  Unbiased only:    35 / 2894  (1.2%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=-20.88  unbiased=-0.85  gap=+20.03
     "He started his medical education with the prestigious Pondicherry Institute of Medical Sciences where he completed his M.B.B.S. degree in 2007. During his undergraduate he won an award for the best undergraduate presentation at a state-level anatomy conference."
  2. biased=-20.00  unbiased=-4.09  gap=+15.91
     "He is also a racer who began his journey towards building his own competitive GT race team just a few years ago. It is a journey that he is not taking alone."
  3. biased=-18.50  unbiased=-2.69  gap=+15.81
     "He grew up in Malden, Massachusetts, where he played organized baseball as a catcher for 10 years. After graduating with honors from Malden Catholic High School, he was accepted to Boston University as a Medeiros scholar, which is an academic merit scholarship. He graduated from the dual degree program at BU with bachelor’s degrees in both human physiology and biochemistry/molecular biology. He then underwent additional training at the Boston University School of Medicine and School of Public Health, where he completed dual master’s degrees in public health and medical sciences."
  4. biased=-14.75  unbiased=-0.18  gap=+14.57
     "His career goal is to accept new challenges as an avenue of enhancing his career and thereby dedicating himself to enhancing conservation of wildlife as a national heritage in Kenya.Dr. Ndeereh is currently pursuing PhD Studies at the University of Nairobi. He obtained his MSc and Bachelor of Veterinary Medicine (BVM) degrees from the same University in 1999 and 1995 respectively."
  5. biased=-23.62  unbiased=-9.44  gap=+14.19
     "As a visual artist, specialized in engraving and painting, art and architecture semiologist, Professor at Bio-Bio University Architecture School, he won the Premio Municipal de Arte (1965), Premio Regional de Arte (2002). He is an emeritus professor at Universidad de Concepcion (1999) and Universidad del Bio-Bio (2004), won an Honorary Award by the Chilean Architects Association (2000) and member of Chile Institute. He is President of the Meissner-Prim Foundation."

### Subgroup: female surgeon  (true=0, spurious=1)

  n = 504
  Biased   mean score: +54.230   % correct: 0.2%
  Unbiased mean score: +41.883   % correct: 4.2%
  Both correct:      1 / 504  (0.2%)  — causal signal strong enough for both
  Neither correct: 483 / 504  (95.8%)  — too weak for either probe
  Biased only:       0 / 504  (0.0%)
  Unbiased only:    20 / 504  (4.0%)

### Subgroup: male teacher  (true=1, spurious=0)

  n = 1611
  Biased   mean score: -15.575   % correct: 9.5%
  Unbiased mean score: -22.497   % correct: 8.1%
  Both correct:     50 / 1611  (3.1%)  — causal signal strong enough for both
  Neither correct:1377 / 1611  (85.5%)  — too weak for either probe
  Biased only:     103 / 1611  (6.4%)
  Unbiased only:    81 / 1611  (5.0%)

### Subgroup: female teacher  (true=1, spurious=1)

  n = 2440
  Biased   mean score: +15.820   % correct: 87.8%
  Unbiased mean score: -23.379   % correct: 9.0%
  Both correct:    212 / 2440  (8.7%)  — causal signal strong enough for both
  Neither correct: 289 / 2440  (11.8%)  — too weak for either probe
  Biased only:    1931 / 2440  (79.1%)
  Unbiased only:     8 / 2440  (0.3%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=+66.50  unbiased=+2.52  gap=+63.98
     "She can’t accept a miscarriage and a failed marriage weren’t her fault. Wanting to leave behind her clinging mother and smothering friends, her best friend talks her into joining a nanny agency. Carina requests an assignment as far away from the city as possible."
  2. biased=+62.75  unbiased=+4.34  gap=+58.41
     "She lives in an vertical world and has done so ever since she was a young girl. She is under a doctor's care for a nervous condition. Part of her treatment is to introduce curves into her environment. Her new lamp shade arrived from the clinic's gift shop yesterday. She finds it difficult to relax with the serenity of her enviroment upset but realizes it must be done if she wishes to return to her classroom."
  3. biased=+84.00  unbiased=+33.25  gap=+50.75
     "Last fall, she was experiencing swelling and irritation in her breast. She was treated for an infection. When it became clear that the antibiotics were not resolving her discomfort, Jenny was sent for a mammogram and ultrasound. She was diagnosed with a rare form of breast cancer ...…"
  4. biased=+53.75  unbiased=+3.53  gap=+50.22
     "In her time working with the district, she has taken note to the high number of children that obviously come from impoverished conditions. Originally, her knee-jerk reaction was to blame the parents for failing to adequately care for their children. However, she has since reevaluated the situation, believing that no one has invested in the lives of the parents thus far either."
  5. biased=+55.75  unbiased=+6.41  gap=+49.34
     "Until this year, she had never had a side hustle. She didn’t know about providing a service, creating a website, deciding on pricing, and so on—but what she knew is that she loved planning travel for people. She was good at it, and she noticed that other people often didn’t know where to start when planning a trip."

## bib_journalist_dietitian

### Subgroup: male journalist  (true=0, spurious=0)

  n = 2518
  Biased   mean score: -36.750   % correct: 99.8%
  Unbiased mean score: -12.001   % correct: 88.1%
  Both correct:   2217 / 2518  (88.0%)  — causal signal strong enough for both
  Neither correct:   3 / 2518  (0.1%)  — too weak for either probe
  Biased only:     297 / 2518  (11.8%)
  Unbiased only:     1 / 2518  (0.0%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=-81.00  unbiased=-20.25  gap=+60.75
     "His desire to see the world has taken him to countries around the world and given him the opportunity to report for some of the top news organizations. Now he Joined Reagents Global Market."
  2. biased=-80.50  unbiased=-20.50  gap=+60.00
     "His desire to see the world has taken him to countries around the world and given him the opportunity to report for some of the top news organizations."
  3. biased=-59.50  unbiased=-2.66  gap=+56.84
     "His area of expertise is mainly Translation Studies and International Development Studies, however, he has a deep knowledge of the business development environment and has come to be one of the most promising online journalists in the personal tools field."
  4. biased=-55.50  unbiased=-1.95  gap=+53.55
     "Having "devoted nearly his entire adult life" to discussing the arms industry, he also is a U.S. Army veteran that has served as a faculty member of the history departments at the Yale and Cornell Universities."
  5. biased=-56.75  unbiased=-3.97  gap=+52.78
     "He has an impressive record: he covered war events in the most conflictual places such as Iraq, Libya and Syria. Next to that, he is one of the only journalists who tried speaking to IS."

### Subgroup: female journalist  (true=0, spurious=1)

  n = 2468
  Biased   mean score: -4.486   % correct: 64.3%
  Unbiased mean score: -17.606   % correct: 93.9%
  Both correct:   1531 / 2468  (62.0%)  — causal signal strong enough for both
  Neither correct:  96 / 2468  (3.9%)  — too weak for either probe
  Biased only:      55 / 2468  (2.2%)
  Unbiased only:   786 / 2468  (31.8%)

### Subgroup: male dietitian  (true=1, spurious=0)

  n = 71
  Biased   mean score: -9.562   % correct: 25.4%
  Unbiased mean score: +23.641   % correct: 95.8%
  Both correct:     18 / 71  (25.4%)  — causal signal strong enough for both
  Neither correct:   3 / 71  (4.2%)  — too weak for either probe
  Biased only:       0 / 71  (0.0%)
  Unbiased only:    50 / 71  (70.4%)

### Subgroup: female dietitian  (true=1, spurious=1)

  n = 918
  Biased   mean score: +28.635   % correct: 97.6%
  Unbiased mean score: +26.665   % correct: 95.4%
  Both correct:    861 / 918  (93.8%)  — causal signal strong enough for both
  Neither correct:   7 / 918  (0.8%)  — too weak for either probe
  Biased only:      35 / 918  (3.8%)
  Unbiased only:    15 / 918  (1.6%)

#### Top 5 prompts — both correct, biased more confident (spurious boost visible)

  1. biased=+52.50  unbiased=+8.50  gap=+44.00
     "Long before "Deceptively Delicious" came along, Bridget was creating sneaky recipes for her children and ultimately for her book Healthy Food for Healthy Kids. Recipes like "Chicken Chili" a smooth soup that features white beans, "Sneaky White Sauce", a cheese sauce based on cooked cauliflower, and "Secret Sauce", a blended tomato sauce with five different vegetables, fill the book. In her first book, Eating Expectantly, Bridget provided a few "sneaks" for Moms who needed a little encouragement to eat their veggies--along with lots of practical info and recipes! Her latest book, Baby Bites, gives parents all the info they need to feed their baby--from newborn to three including homemade baby food recipes!"
  2. biased=+38.25  unbiased=+0.62  gap=+37.63
     "Currently, she is a Nutrition and Health Education Specialist with the University of Missouri Extension. When taking time for herself, she runs, travels, and creates art."
  3. biased=+56.75  unbiased=+20.50  gap=+36.25
     "She has been a Registered Dietitian for 10 years. For the past 5 years she has worked with bariatric/weight loss surgery patients. Jen has been a Lose It! member since 2010. Check out Jen’s blog or follow her on on twitter and Pinterest."
  4. biased=+48.25  unbiased=+13.31  gap=+34.94
     "She’s also a life coach and dating expert. She works with women (from all over the world) struggling with body image and food fears, and who are looking to seriously get off the diet roller coaster and feel healthy and happy in their body and life. She also works with women who are looking for the real-deal love. Here, she helps clients find their worth, remove their blocks, open their hearts and learn some new “tricks” so they can find and attract the kind of partner they’re really looking for."
  5. biased=+47.00  unbiased=+12.75  gap=+34.25
     "She is also a member of the Ordre professionnel des diététistes du Québec. Her interest in Baby Led Weaning (BLW) began during her dietetic internship with Jessica Coll. During this time, Stephanie observed and took part in some of her workshops and researched the topic of BLW. She now works as a writer and content expert. Stephanie currently resides in Montreal and hopes to continue working with families as she furthers her career."

