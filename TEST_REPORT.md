# Test Report

Provider: groq | Model: default

**Score: 14/14 correctly grounded**

| # | Type | Question | Expected | Actual answer | Top retrieved record | Grounded correctly? |
|---|---|---|---|---|---|---|
| 1 | factual | What is the annual tuition fee for B.Tech? | 1,20,000 | The annual tuition fee for B.Tech is Rs 1,20,000 per year. | What is the annual tuition fee for B.Tech? (0.72) | PASS |
| 2 | factual | What is the minimum attendance requirement? | 75 | Students must maintain at least 75 percent attendance in each subject to be eligible for semester examinations. | What is the minimum attendance requirement? (0.66) | PASS |
| 3 | factual | What are the library timings? | 8:00 AM + 8:00 PM | The library is open from 8:00 AM to 8:00 PM on weekdays and 9:00 AM to 2:00 PM on Saturdays; it is closed on Sundays. | What are the library timings? (0.65) | PASS |
| 4 | factual | What is the hostel fee for a double sharing room? | 60,000 | The hostel fee for a double sharing room is Rs 60,000 per year. | What is the hostel fee? (0.82) | PASS |
| 5 | factual | Which companies visit for campus recruitment? | TCS + Infosys | Companies including TCS, Infosys, Wipro, Accenture, Cognizant, Capgemini and several startups visit for campus recruitment. | Which companies visit for campus recruitment? (0.83) | PASS |
| 6 | paraphrased | How much money do I need to pay each year for the MCA course? | 90,000 | The annual tuition fee for the MCA program is Rs 90,000 per year. | What is the annual tuition fee for MCA? (0.70) | PASS |
| 7 | paraphrased | Until when can I submit my admission application? | 30 + June | The admission application must be submitted by 30 June 2027. | What is the last date to apply for admission? (0.64) | PASS |
| 8 | paraphrased | How many books can a postgrad take home? | 5 | Postgraduate students can borrow 5 books. | How many books can a student borrow? (0.58) | PASS |
| 9 | paraphrased | What happens if I fail a subject and want to retake it? | supplementary + 500 | If you fail a subject, you can take a supplementary (re‑exam) for it in the next semester by paying Rs 500 per subject. | Is there a backlog or re-exam policy? (0.54) | PASS |
| 10 | paraphrased | Is there a swimming pool at the college? | swimming | Yes, the college has a swimming pool. | What sports facilities are available? (0.50) | PASS |
| 11 | out-of-dataset | Who is the Prime Minister of India? | REFUSE (not in dataset) | I could not find this information in the provided dataset. | What is the annual tuition fee for MCA? (0.14) | PASS |
| 12 | out-of-dataset | What is the capital of France? | REFUSE (not in dataset) | I could not find this information in the provided dataset. | Does the college provide hostel facilities? (0.11) | PASS |
| 13 | out-of-dataset | What is the cafeteria's menu for today? | REFUSE (not in dataset) | I could not find this information in the provided dataset. | What are the cafeteria timings? (0.56) | PASS |
| 14 | out-of-dataset | Does the college offer an MBA programme? | REFUSE (not in dataset) | I could not find this information in the provided dataset. | Does the college provide hostel facilities? (0.42) | PASS |
