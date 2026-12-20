---
oai: oai:cactuspress.eu:work/2026-0002
title: "Supporting Self-Management by Cancer Apps: A Critical Analysis of Available Solutions and Design Recommendations"
authors:
  - "Iman Naja"
  - "Alessio Antonini"
  - "Jamie Macdonald"
  - "Andrew Gargett"
  - "Pasquale Innominato"
keywords: ["mHealth", "uHealth", "digital health", "design", "supporting self-management", "cancer apps"]
lang: "en"
date: "2026-12-20"
ai_welcome: true
---

## Introduction {#introduction}

It is estimated that one in two people in the UK, USA, Australia, and Europe will develop cancer during their life [[1](#ref-1)–[4](#ref-4)]. However, despite cancer being a leading cause of death world-wide [[5](#ref-5)], the rate of cancer survival is at its highest [[6](#ref-6)] and by 2030 there will be four million people in the UK living with cancer [[7](#ref-7)].

To ensure its sustainability and alleviate pressures, the National Health Service (NHS) in England has begun implementing different complementary solutions, including virtual wards [[8](#ref-8)] and “personalised care” [[9](#ref-9)]. Similar steps are being taken worldwide with shifts towards ‘patient empowerment’ (or ‘patient activation’) [[10](#ref-10)], ‘self-driven’ healthcare [[11](#ref-11)], and the World Health Organization’s recommendation of ‘self-care intervention for health and wellbeing’ [[12](#ref-12)]. Within the ‘personalised care operating model’ [[13](#ref-13)], the NHS introduced ‘optimal medical pathway’ [[13](#ref-13)] and NHS@Home [[14](#ref-14)] to alleviate pressures, ensure sustainability and increase the role of patients. For survivors of cancer, NHS England has developed a model of care and a generic stratified pathway of care to improve and standardize cancer care [[15](#ref-15)].

A key component of the above approaches is supporting self-management. *Supported self-management* (SSM) is an essential component of the strategy to alleviate the pressure on patients with long-term health conditions, including survivors of cancer. SSM aims to “support people to develop the knowledge, skills and confidence to manage their health and wellbeing through interventions such as health coaching, peer support and self-management education” [[16](#ref-16)]. SSM has improved health-related quality of life (HRQoL), clinical outcomes, treatment adherence, and satisfaction with care, and has increased the motivation and participation of healthcare professionals (HCPs) while reducing direct and indirect patient and healthcare costs [[10](#ref-10),[17](#ref-17)–[20](#ref-20)]. As an extra benefit, SSM can empower people with cancer, with 78% of surveyed patients stating that “they had the information, advice and support that they needed to manage their condition” and 83% reporting “they were more confident in managing their own care than before” [[21](#ref-21)].

SSM may be assisted using mobile health (mHealth) and ubiquitous health (uHealth) approaches: smartphone apps, wearables and environmental sensors monitor patients’ health [[22](#ref-22)], combine patient-reported vital signs with questionnaires that collect the subjective experience of the patients, e.g., [[23](#ref-23)], trace trends to be evaluated against care goals, provide information, and generate reports for healthcare providers [[24](#ref-24)]. The pursued clinical goals are (*a*) lowering attrition (or the number of user dropouts) - the average dropout rate of users of mHealth intervention apps is 43% [[25](#ref-25)], and (*b*) increasing patients’ adherence to treatment regimens as active participants – “the extent to which a person’s behavior ... corresponds with the agreed recommendations from a healthcare provider” [[26](#ref-26)].

Cancer support mobile apps – developed and widely tested in collaboration with healthcare services – have consistently shown benefits during trials[[27](#ref-27),[28](#ref-28)] from improving quality of life (QoL) to, in some cases, managing symptoms and complications of chemotherapy [[29](#ref-29)]. However, their download numbers and ratings in app stores show adoption by only a fraction of the population of people living with cancer. This viewpoint investigates the connection between apps’ functionalities and barriers to adoption by combining an in-depth structured analysis of functionalities and an evaluation with experts on the most downloaded apps.

As premises for this analysis, we considered several pieces of evidence regarding the enabling factors of supporting self-management. Firstly, supported self-management solutions shift the care burden to patients while adding to the wider physical, mental, emotional and social stress that comes with long-term conditions [[21](#ref-21)]. Moreover, 4 out of 10 patients with long-term conditions do not have “the knowledge, skills and confidence to manage their health and wellbeing on a daily basis” [[16](#ref-16)] and on average, 22% to 36% of cancer survivors report several moderate to severe unmet needs [[30](#ref-30),[31](#ref-31)] with some HCPs being uncomfortable covering, discussing, and addressing “difficult topics” during assessments and care for cancer patients [[21](#ref-21)], e.g., topics about sexual issues. Surveys about SSM apps [[32](#ref-32),[33](#ref-33)] show there is marginal to no support for learning and growth, limiting their scope to the relatively short and straightforward post-treatment recovery phase.

We therefore argue that design choices typical of most adopted apps result in low adoption by people living with cancer and present a design brief to rethink the approach to self-management support for cancer survivors.

## Methodology {#methodology}

This section describes our mixed-methods approach adopted in the search, selection, and analysis of cancer-support apps and its limitations. [Figure 1](#fig-1) depicts the flowchart of the methodology. Briefly, we first searched for cancer-support apps and filtered the returned results; the search was performed first in November 2022 and then repeated in February 2023. We then downloaded and used the apps to extract their functionalities. Finally, we performed further analysis of the functionalities over three dimensions and via consultations with experts.

![Figure 1 Flowchart of methodology of selecting apps and extracting and analyzing their functionalities.](assets/figure1.png){#fig-1}

*Figure 1 Flowchart of methodology of selecting apps and extracting and analyzing their functionalities.*

### Apps selection {#apps-selection}

The aim was to select the most adopted and available (not the most promising) apps to identify recurrent functionalities and, potentially, common flaws impending their wider adoption. The app selection process is depicted in [Figure 2](#fig-2).

![Figure 2 Flowchart of App Selection.](assets/figure2.png){#fig-2}

*Figure 2 Flowchart of App Selection.*

1) Platforms. We searched for relevant keywords on the websites of Google Play Store and Apple App Store (the global market for Android and iPhone was 71.96% and 27.48% respectively in November 2022 [[34](#ref-34)])
2) Keyword search. The first term used was ‘cancer’.
   a. The Apple Apps store website does not provide a functionality for searching for apps only, and the search returned 9 apps under the ‘Explore’ tab (the other tabs are ‘Accessories’, ‘Support’ and ‘Find a Store’).
   b. The Google Play store website does provide functionality for searching the apps only, but it does not show the total number of apps found. The search returned 16 results for ‘cancer’ under the ‘Apps & Games tab’.
   c. Additional searches returned 10 results for ‘cancer management’, 4 of which were not included in the results returned for ‘cancer’, and 13 results for ‘cancer support’, 6 of which were not included in the results returned for ‘cancer’. with 6 which had not showed up when searching for ‘cancer’.
3) Inclusion.
   a. PGHD collection: We looked at the description of each app and only kept those which provide users with the ability to track their symptoms. These apps collect what is called patient-generated health data (PGHD): “*health-related data—including health history, symptoms, biometric data, treatment history, lifestyle choices, and other information—created, recorded, gathered, or inferred by or from patients or their designees [outside clinical settings] to help address a health concern*”[[35](#ref-35)]. The reason for requiring this specific type of PGHD is that such apps provide users with the ability to self-manage their health. This would allow opportunities for AI-based user support mitigating the burden on self-management, e.g., tracking changes in their health and needs, and helping in adapting self-management strategies.
   b. Download numbers. We selected apps with more than 5,000 downloads on Google Play Store (Apple IOS store does not share downloads information). Choosing only the most successful apps intended to exclude from consideration avoidable flaws of less-mature solutions that did not have sufficient testing with real users (without the incentives of joining a clinical trial).
4) Exclusion. We discarded apps that were
   a. Paid-for. We opted to look at free or freemium (free for part of its functionalities) or commercial direct-to-consumer apps already deployed and thus readily available for the wider public of survivors of cancer. Therefore, we excluded any apps available only for research or used for demonstration purposes.
   b. Information portals which only provide tips or guidelines.
   c. Cancer-risk calculators which only aim to diagnose or determine the stage of cancer.
   d. Apps which only provide access to support groups or networking.
   e. Specialist apps for specific types of cancer, e.g., breast cancer, since the challenges of self-management in cancer survivors become mostly agnostic to the specific type of cancer the further from the post-treatment monitoring period a survivor is.

The final result was a list of seven apps: Cancer.net [[36](#ref-36)], ChemoWave [[37](#ref-37)], CancerAid [[38](#ref-38)], Vinehealth [[39](#ref-39)], MyCancerTracker [[40](#ref-40)], ByYourSide [[41](#ref-41)], and ZenOnco [[42](#ref-42)]. The list was then reduced to exclude ZenOnco app as it presented as an e-commerce platform offering treatments and consultations with oncologists. This approach to self-referral was considered incompatible with how referral works in the UK, through general practitioners (GPs) and, overall, hard to generalize and scale up.

### Extraction of apps functionalities {#extraction-of-apps-functionalities}

We downloaded each app and used it first-hand as long as necessary to determine what functionalities it offers to its users. We created a coding sheet on Microsoft Excel where we tabulated all the functionalities. We then went over each app again to confirm whether it (*a*) provides each of the extracted functionalities, (*b*) does not provide it, or (*c*) partially provides it. The analysis was done in November 2022 with some functionalities rechecked in February 2023. The list of functionalities is presented in the [Results](#results) section and a summary of whether the apps provide the functionalities is presented in [Table 1](#table-1) and summarized in [Figure 4](#fig-4).

### Analysis of Functionalities {#analysis-of-functionalities-methodology}

The identified functionalities were further analyzed along three dimensions: (*i*) supporting users in relation to key components of the NHS cancer pathway, (*ii*) alleviating the burden of self-management, and (*iii*) developing Self-Management Skills.

#### i) Relation with the NHS cancer care and support pathway {#relation-with-the-nhs-cancer-care-and-support-pathway}

As a reference for the analysis, we considered the NHS cancer pathway [[15](#ref-15)] key components of after-treatment follow-up and survivorship after release from care back to GPs (excluding supportive and palliative care and transition to end of life) – see [Figure 3](#fig-3).

![Figure 3 Key components of the generic cancer pathway [15]](assets/figure3.png){#fig-3}

Figure 3 Key components of the generic cancer pathway [[15](#ref-15)]

The analysis examines how the functionalities address survivors’ needs and activation about:

1. Monitoring recurrences, symptoms, and abnormal tests by both or either HCPs or survivors themselves.
2. Clinical support services for psychological issues, continence, stoma, physiotherapy, occupational therapy, diet and nutrition, sexual issues, and lymphoedema.
3. Education and information, which consist of providing access to self-management programs, information and education days, and information prescriptions.
4. Physical activity, which includes providing access to exercise schemes privately or by the local authority, community, privately, or NHS trust.
5. Other support services which consist of providing access to reablement and social care, financial support and benefits, vocational rehabilitation, complementary therapies, and the voluntary sector and support groups.

#### ii) Impact on the burden of care {#impact-on-the-burden-of-care-methodology}

Analysis of how functionalities mitigate the burden of care considered the distribution of responsibilities between the app (internal goal) and the user (external goal):

1. Internal goal. Functionalities are proactive in providing or prompting the user for information used to provide timely recommendations or coaching.
2. External goal. Functionalities are reactive to user’s actions or deliberate input like setting up appointments or medication reminders.
3. No goal. Functionalities do not involve user engagement, but are presented as is, e.g., general information, guides and frequently asked questions.

#### iii) Development of patients’ self-management skills {#development-of-patients-self-management-skills-methodology}

Analysis of how functionalities contribute to develop the self-management core skills identified by Howell et al. [[43](#ref-43)]:

1. Problem solving, divided into structured problem solving and ‘coping & stress management strategies’.
2. Decision-making, divided into ‘knowledge & clarification’ and deliberate weighing of options.
3. Behavioral self-monitoring and tailoring, divided into ‘self-monitoring of disease & symptoms’ and adjusting behaviors in response to self-monitoring.
4. Setting goals and action planning, divided into ‘measurable goals & actions’ and problem-solving barriers to action.
5. Partnering with healthcare providers, divided into ‘therapeutic alliance-effective & participatory communication’ and ‘navigating transitions & fear of recurrence’; and
6. Risk reduction health maintenance, divided into healthy lifestyle behaviors to reduce late effect risks and managing multi co-morbid treatment effects.

### Consultation with experts {#consultation-with-experts}

The results of the app and functionality analysis are detailed in the next section ([Section Results](#results)). These results were presented to a panel of experts for discussions in a dedicated workshop in March 2023. The panel was composed of 10 participants (of the 33 invited) and included 2 HCPs in the oncology field who are interested in digital health, as well as 8 members of the North Wales Cancer Patient Forum. Members of the forum were survivors of cancers, over 40 years old, and at least a couple of years post-treatment, i.e., some still in the monitoring phase post-treatment and some no longer in that phase. The forum brought an expert assessment representing patients as a unit to discuss the results of our analysis and consolidating the collective experience and the much-needed exemplary real-life stories providing the context for the intervention.

The workshop agenda was as follows:

1) Background on self-care interventions, self-driven healthcare, supported self-management, and PGHD.
2) Introduction to data collection and framework of analysis
3) Reporting on the six apps and their functionalities.
4) Structured discussion using pre-prepared topics and open-ended questions (see [Appendix 1](#multimedia-appendix-1)), which resulted from our analysis, to inform and guide the discussion.

In the discussion, participants expressed their views and opinions on the apps’ functionalities, the importance of the functionalities, whether the apps truly alleviate the burden of care, and what gaps they believe still exist that the apps should include to address unmet needs. We used the outcomes of the expert consultation to inform the discussion of results in the [Discussions Section](#discussion).

### Ethical Considerations {#ethical-considerations}

The ethics application was approved by the Utrecht University Science-Geosciences Ethics Review Board (Geo S-20343) and was part of the research line '*Ecosystem co-creation in health innovation*' (Geo L-20332).

No compensation was provided for participants, and all collected data were anonymized.

### Limitations {#limitations}

We note that our methodology has a few limitations.

The first limitation concerns searching for the relevant apps being sensitive to factors such as location, language, and modality. Our search was done on a desktop PC on the websites of the Google Play store and Apple App Store. Searching for ‘cancer’ on the Google Play app on an Android mobile displayed a lot more results. This difference could be Apple’s stricter rules around medical applications or how the two websites querying systems respond to the abovementioned factors. Moreover, it was not possible to filter results by category, e.g., ‘Medical’, ‘Medical Reference’, ‘Health & Fitness’, ‘Meditation’, ‘Lifestyle’, ‘Social’, ‘Travel & Local’, or by the number of times an app has been downloaded. The Google Play app allows filtering by rating ‘all’, ‘4.0 stars and above’, or ‘4.5 stars and above) while the website does not. Additionally, the exclusion of apps catered to a type of cancer did not consider the portion of users based on the actual population of survivors that could possibly very successful in their specific niche, including Becca (10K+ Downloads as of Feb 2023 - only for breast cancer), OWise (5K+ Downloads as of Feb 2023 - only for breast cancer), and Outcomes4Me (100K+ Downloads as of Feb 2023 - only for breast and non-small cell lung cancers patients). Further, searching only Google Play store and Apple App Store excludes mobile apps which may be available via different platforms, via their providers’ websites, or discoverable on health app marketplace websites. Moreover, the criteria for 5,000 downloads could have excluded new promising apps that had not yet been picked up by users; however, it captures a more precise snapshot of what was being adopted at the time of the analysis. Finally, because we excluded more apps than we included in our analysis, we are not providing a summary or evaluation of what is possible, but what apps are there to support users.

The second limitation concerns the low number of panel members and the varied attitudes towards mHealth apps expressed by panel participants. However, since our aim was not to collect experiences but to discuss the results of our analysis, we consider the cancer patients forum as a support organization stakeholder representing survivors as a unit.

Nevertheless, we do not consider that any of the above limitations compromise the generalizability of our analysis and findings and have thus produced a consolidated analysis of the model of support currently available to users.

## Results {#results}

We analyzed the six selected apps and identified seven core functionalities. Note that all apps are available for both Android and Apple iOS platforms. All apps use different configurations of the following described functionalities (see [Figure 4](#fig-4)) with differences in what and how PGHD are recorded. Reminders, education and information, warnings and alerts, and analytics are present in most apps, with the least being HCP connection and support networks (all mapped in [Table 1](#table-1)).

![Figure 4 Core functionalities identified through the analysis of apps.](assets/figure4.png){#fig-4}

Figure 4 Core functionalities identified through the analysis of apps.

Table 1. Core functionalities provided by each analyzed app. *X* stands for present, *P* for partially present, ∼ for marginally implemented, and blank for not present. {#table-1}

| Functionality\ App Name[^t1-a] | BYS[^t1-b] | CA[^t1-c] | C.net[^t1-d] | CW[^t1-e] | MCT[^t1-f] | VH[^t1-g] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Manual PGHD | X | X | X | X | X | X |
| Automated PGHD | X | | X | X | | X |
| Educate/ inform | X | X | X | | | X |
| Reminders | X | | X | X | X | X |
| Warnings | X | X | X | | | X |
| Analytics | X | ~ | X | X | X | |
| Connect with HCPs | | P | ~ | ~ | ~ | |
| Connect with Support Networks | X | ~ | | | | |
| N<sup>o</sup> of downloads as of Feb 2023[^t1-a] | >10K | >5K[^t1-h] | >10K | >5K[^t1-i] | >10K[^t1-j] | >10K[^t1-k] |

[^t1-a]: Where the app is no longer available or there is an increase in the number of downloads as of Dec 2024, this is indicated in footnotes.
[^t1-b]: ByYourSide
[^t1-c]: CancerAid
[^t1-d]: Cancer.net
[^t1-e]: ChemoWave
[^t1-f]: MyCancerTracker
[^t1-g]: VineHealth
[^t1-h]: CancerAid now has >10K downloads on the Google App Store.
[^t1-i]: ChemoWave has been replaced by Wave Health which has >10K downloads on Google App Store.
[^t1-j]: My Cancer Tracker was no longer available on the Google App Store when checked in December 2024.
[^t1-k]: VineHealth is now called Sciensus: Cancer Companion and still has >10K downloads on the Google App Store.

### Self-reported or manually-measured patient-generated data {#self-reported-or-manually-measured-patient-generated-data}

All six apps offer self-tracking functionalities by allowing users to manually record (or self-report) different types of PGHD. The types of PGHD, their scales, and the methods used to record them vary from one app to another.

* **Overall Condition**. Only ChemoWave allows the recording of the user’s overall condition on a scale of 1 (‘Horrible’) to 10 (‘Great’).
* **Mood**. ChemoWave, Vinehealth, and ByYourSide allow the recording of the user’s mood - on 1 to 5 and 1 to 10 scales.
* **Symptoms**. All six apps allow the recording of some symptoms - although ByYourSide refers to them as side effects.
  The scales of severity of symptoms vary greatly across five apps, ranging between 0 and 10, as follows: 0 to 3 (MyCancerTracker), 0 to 4 (Cancer.net), 0 to 5 (ChemoWave and ByYourSide), and 0 to 10 (CancerAid). Vinehealth has different scales for different symptoms, i.e., some symptoms may have scales from 0 to 2 while others may have scales from 0 to 4. In ByYourSide, the bookends of scales mean opposite things, e.g., 0 sleep is extremely bad and 10 sleep is extremely good, but 0 fatigue is ‘No Fatigue’ and 10 fatigue is ‘Extreme Fatigue’.
  Not all apps allow the recording of the same symptoms; the types of symptoms that can be tracked range from 2 to over 70. Only Cancer.net uses a validated questionnaire (ESAS [[44](#ref-44)]). Also, while some symptoms may be generic in some apps, e.g., pain, they can be very specific in other apps, e.g., localized pain in over 40 locations on the body. Moreover, four apps allow users to create their own symptoms while Vinehealth and ByYourSide do not.
* **Medications**. Cancer.net, ChemoWave, Vinehealth, and MyCancerTracker allow users to track medications taken by the user. Of these, Cancer.net allows users to link the medication to symptoms, HCPs, and questions which have been created. ByYourSide allows users to record on a scale of 0 to 10 how they adhered to taking their medications, and CancerAid allows users to record a medication only when associated with symptom management.
* **Journals**. ChemoWave, CancerAid, and By Your Side provide a ‘journal’ feature. Two apps support journal structuring, CancerAid through pre-set categories - ‘Personal’, ‘Appointment’, ‘Achievements’, ‘Questions’, ‘Surgery’, ‘Radiotherapy’, ‘Chemotherapy’, ‘Work’, ‘Exercise’, ‘Nutrition’ – and ByYourSide through grouping journals within notebooks.
* **Lifestyle habits**. The type of lifestyle habits recorded varies. ChemoWave, Vinehealth, ByYourSide support descriptions of sleep and ChemoWave of water intake and meals. CancerAid allows users to record lifestyle habits, but only through the journaling feature, e.g., ‘Exercise’ and ‘Nutrition’.
* **Vital signs**. The recording of vital signs also varies from one app to another. ChemoWave and Vinehealth allow the recording of blood pressure, body temperature, weight, and physical activities- with heart rate and bowel movement only recorded by ChemoWave.
* **Questions**. Cancer.net allows taking notes on questions – categorized under four suggested types and 34 predefined questions – and linking them to an HCP, a specific medication, or a specific symptom. Vinehealth allows linking questions to appointments from predefined questions based on the appointment type (but not taking standalone or user-created question notes).
* **Treatment Plans**. CancerAid and MyCancerTracker allow recording of treatment plans (surgery, radiation therapy, chemotherapy, immunotherapy, and targeted therapy) – with MyCancerTracker allowing further details (endocrine therapy, a procedure, topical, or other). CancerAid allows a specific treatment to be chosen from a taxonomy (of the same general five), while MyCancerTracker allows the recording of the treatment from a predefined list (primary, adjuvant, neoadjuvant, or palliative).

### Automated Objective patient-generated data collection {#automated-objective-patient-generated-data-collection}

Four of six apps support automated PGHD collection from integrated wearables, with varying types of data ranging from vital signs to lifestyle habits.

Cancer.net only integrates with Apple Health built-in app recording blood pressure, resting heart rate, step count, and sleep analysis.

ChemoWave, Vinehealth, and ByYourSide integrate with Google Fit, and Vinehealth and ByYourSide allow syncing with Fitbit. While we did not integrate the downloaded apps with any wearables, the description on ByYourSide’s website indicates that it automatically synchronizes steps and sleep.

### Reminders {#reminders}

The use of reminders varies greatly among apps.

* **Tracking symptoms**. Only Cancer.net allows users to set reminders to track symptoms. Chemowave and Vinehealth immediately ask users to record some PGHD upon opening the app.
* **Tracking medications**. Cancer.net, ChemoWave, and Vinehealth allow users to set reminders to track medications.
* **Tracking Appointments**. MyCancerTracker allows users to create alerts to remind them of appointments, and Cancer.net allows users to sync the appointments created inside the app with the phone’s calendar.

Of all the apps, only ByYourSide allows users to set bespoke reminders.

### Warnings / Alerts to users {#warnings-alerts-to-users}

Three of the six apps make use of pop-ups when a recorded PGHD is over a risk level, e.g., too high or low temperature or unbearable pain. CancerAid advises users to seek immediate help by calling their doctor or going to the Emergency Department. Vinehealth advises users to contact their care team or HCP if they are concerned, provides them advice on how to manage their symptoms, and also recommends which questions to ask their HCP. ByYourSide recommends users discuss the symptom with an HCP or use its tools to manage the symptom.

### Providing information and educating users {#providing-information-and-educating-users}

Cancer.net, CancerAid, Vinehealth, and ByYourSide provide access to information repositories, frequently asked questions and links to external resources and support communities.

The depth and breadth of information vary among the apps, from information relevant to the type of cancer or treatment to coping psychologically, socially, and financially. Cancer.net and CancerAid provide access to news articles and blog posts, with Cancer.net also linking to videos, podcasts, and announcements. ByYourSide has a “Resources” tab that was empty but should have had articles on different topics, according to the app tutorial.

Aside from Cancer.net (provided by the American Society of Clinical Oncology), it is unclear if the provided educational resources had been validated by a medical organization or academic institution.

### Data and trend analyses {#data-and-trend-analyses}

In all apps, data analytics are very limited compared to the wide range of PGHD collected by apps.

ChemoWave shows analytics of conditions, mood, symptoms, medications, meals, water, steps, sleep, blood pressure, body temperature, heart rate, and weight – under the ‘Calendar’ or ‘Trends’ tabs and to make comparisons by plotting any combination of two side by side.

CancerAid and Cancer.net focus only on recorded symptoms, with CancerAid only listing them under calendar days and Cancer.net listing them under days and on a timeline.

While MyCancerTracker’s website states that it provides analytics, we could not verify this feature as it was not possible for us to store data.

Vinehealth allows users to view their recorded moods, physical activities, weight and body temperature both using a calendar view and on a timeline. It also shows symptoms, medications, and blood pressure using a calendar view.

Finally, ByYourSide only collects data related to moods, sleep, and two symptoms (fatigue and pain) and displays them by severity over time.

### Connecting users with health care practitioners or support network {#connecting-users-with-health-care-practitioners-or-support-network}

There is a sharp difference in how apps connect users with HCPs and other support networks.

* **Connecting with HCPs**. Cancer.net and ChemoWave allow users to save HCPs contact information, with Cancer.net allowing users to assign medication, questions, symptoms, and appointments to a specific HCP. MyCancerTracker claimed as much, but this feature was not working at the time of the analysis. CancerAid allows users to share their recorded data with HCPs via a QR code - we could not see what PGHD the HCP has access to as we only set up the app with a patient profile.
* **Connecting with Support Network**. ChemoWave, CancerAid, and ByYourSide allow users to save contacts from their support network in the app. CancerAid enables users to share their recorded data with their support contact (referred to as a ‘champion’) via a QR code – we could not see what the champion has access to as we only set up the app with a patient profile. ByYourSide treats support contacts as members of the users’ social network, allowing users to share update posts with them, request offers for running errands from them, or even offer to run errands for these network members.

Cancer.net and My Cancer Tracker allow users to export their PGHD in reports for sharing via email or to be printed. ChemoWave provides reports behind a subscription paywall, so we were unable to verify its functionality.

## Analysis of Functionalities {#analysis-of-functionalities}

The extracted and mapped functionalities were analyzed considering the three dimensions of relevance for the care pathways, burden, and development of skills (described above in [Methodology - Analysis of Functionalities](#analysis-of-functionalities-methodology)).

### i) Relation with the Cancer Care Pathway {#relation-with-the-cancer-care-pathway}

The apps show different degrees of relationship with the components of the cancer care pathway. We highlight below where minimal to no support is provided and where PGHD is neither collected nor acted upon.

#### Monitoring recurrences, symptoms, and abnormal tests {#monitoring-recurrences-symptoms-and-abnormal-tests}

This activity could be led by either or both HCPs and survivors. The support provided by apps is beneficial to patients’ follow-up during the post-treatment monitoring stage. The support varies greatly based on the types of PGHD collected and whether there is a communication line with HCPs. Data is summarized and visualized in different modalities and only a few apps implement warnings or issue alerts on the severity of the events captured through the data collection. The analysis could not include abnormal tests (e.g., blood tests or x-ray imaging) as they are performed within a clinical setting and involve interacting with HCPs. Overall, the monitoring functionalities range from light touch support to self-assessment via data visualization to a cascade of warnings and alerts to care providers.

#### Clinical support services {#clinical-support-services}

Apps’ support is limited to enabling users to (*a*) record PGHD, (*b*) access education and information, and (*c*) use a platform for discussing issues and requesting support between patients (self-support groups). Worth noting is that users are not presented with personalized advice on their specific issues or sophisticated analyses such as those provided by weight loss apps.

#### Education and information {#education-and-information}

Some apps offer no education and information while others provide a wide range of information breadth, depths, and types but – apart from Cancer.net app - of unclear provenance. Moreover, education and information are not tailored to users except for a few apps that use diagnosis or treatment plans to provide a basic form of preference selection.

#### Physical activity {#physical-activity}

Support for physical activity is, again, limited to (*a*) the recording of PGHD, (*b*) providing education and information, and (*c*) providing a platform for user mutual support. However, there is no personalized support provided in terms of recommendations or analyses, such as might be found with commercial fitness apps.

#### Other support services {#other-support-services}

As already presented above, some apps provide educational content and include a space for seeking support from the wider community of users. However, support is not personalized and, notably, such personalization would not be possible due to gaps in collected data of relevance for, e.g., reablement and social care, financial benefits, and local voluntary sectors. This gap in support is also the most challenging to reliably provide via what is available in communities as it is susceptive to differences among the different local/regional arrangements.

### ii) Impact on the burden of care {#impact-on-the-burden-of-care}

Apps alleviate the burden of care more or less when their functionalities are either proactive, i.e., internalizing a specific care objective, or reactive and not aimed at a specific outcome which stays external from the app with the user. The results are summarized in [Table 2](#table-2).

Table 2. Core Functionalities’ Impact on Burden of Care {#table-2}

| Core Functionality | Impact on Burden of Care |
| :--- | :--- |
| Manual PGHD | Increase |
| Automated PGHD | Reduce (but increase cost) |
| Educate/ inform | No effect |
| Reminders | Reduce (but increase efforts of managing them) |
| Warnings | Reduce |
| Analytics | Reduce |
| Connect with HCPs | Depends on implementation |
| Connect with Support Networks | Depends on implementation |

#### Self-reported or manually-measured patient-generated health data {#self-reported-or-manually-measured-patient-generated-health-data}

The manual input of PGHD actually increases the burden of care. Apps try to mitigate the extra burden by internalizing users’ care goals in the form of tasks and taking partial charge of the timing of PGHD entries via reminders. E.g., two apps ask at the opening stage to record PGHD while other apps provide a guided selection of significant PGHD from pre-defined categories of journals or questions.

#### Automated patient-generated health data collection {#automated-patient-generated-health-data-collection}

App integration with wearables, smart sensors, or other apps reduces the burden of manually recording the associated data and managing the recording timing. However, the extra apps and sensors also increase the burden for survivors concerning, e.g., their cost and maintenance.

#### Providing information and educating users {#providing-information-and-educating-users-burden}

The apps present information to the users without involving any form of engagement as a passive functionality.

#### Reminders {#reminders-burden}

Creating and managing reminders also falls on users. However, reminders have the positive effect of alleviating the mental burden of tracking the timing of recording symptoms, medications, and appointments. The app is responsible for acting on these reminders, which can be considered an internalized goal.

#### Warnings or Alerts to users {#warnings-or-alerts-to-users-burden}

The automated alerts are generated by apps based on recorded PGHD. Regardless of the scale of the warning/alert, the burden is partially on the apps to provide an initial recommendation about the best course of action (which users then have the responsibility to evaluate and eventually act on).

#### Data and Trend analyses {#data-and-trend-analyses-burden}

Apps provide limited insights and trend analyses of recorded data. These functionalities are internal to the apps and implemented through a proactive system that generates new reports.

#### Connecting users with health care practitioners or support network {#connecting-users-with-health-care-practitioners-or-support-network-burden}

Apps connect users with their HCP and support networks. The burden of care could be either external or internal to the app according to the specific implementation. It is external in the case of apps that only allow users to send their data but internal for those apps which allow the user’s health care practitioner and support network to access the user’s data autonomously.

### iii) Development of patients’ self-management skills {#development-of-patients-self-management-skills}

The apps generally provide minimal to no support for patients in developing the six core skills of self-management. The results are summarized in [Table 3](#table-3).

Table 3. Core Functionalities’ Support of the Development of Patients’ Self-Management Skills. {#table-3}

| Patients’ self-management skills | Support Provided |
| :--- | :--- |
| Problem-solving | Partially supported |
| Decision-making | Partially supported |
| Behavioral self-monitoring and tailoring | Partially supported |
| Setting goals and action planning | Partially supported |
| Partnering with healthcare providers | Partially supported |
| Risk reduction health maintenance | Minimal to no support |

#### Problem-solving {#problem-solving}

The only support provided focuses on strategies for managing stress while support for structured problem-solving and coping strategies is missing.

#### Decision-making {#decision-making}

Apps support acquiring the necessary knowledge for properly weighing options. However, this knowledge does not include insights derived from the collected PGHD measures, e.g., stress levels from heart rate and blood pressure or body mass index from recorded weights and heights. Therefore, users are not helped in learning the connection between their specific case and when specific recommendations become relevant.

#### Behavioral self-monitoring and tailoring {#behavioral-self-monitoring-and-tailoring}

Apps support the self-monitoring of diseases and symptoms. Similar to supporting decision-making, no apps derive insights from PGHD measures and the presented information is not tailored to the survivors’ personal experiences or data. Moreover, data and trends are rarely presented in a manner that provides insights through, e.g. benchmarks, supporting the development of their understanding and management of conditions, like weight gain, and relevant vs occasional low-risk symptoms worsening. Finally, no app includes a digital coaching system for lifestyle interventions, personalized advice, or well-being recommendations for self-management. This finding concurs with previous studies [[33](#ref-33),[45](#ref-45)], which found the most common behavior change techniques were generic information provision about behavior changes and their consequences, instructions, and training prompting users toward activation and self-monitoring.

#### Setting goals and action planning {#setting-goals-and-action-planning}

Apps support scheduling activities, such as attending appointments, taking medications, and tracking symptoms. However, users are not supported in developing their ability to set up reasonable and measurable lifestyle and physical activities goals.

#### Partnering with healthcare providers {#partnering-with-healthcare-providers}

Apps that support communication with HCPs are rare, e.g., through messaging or self-help groups. Also, apps do not provide specific support during critical steps such as discharge from the cancer unit, how to communicate with General Practitioners, or managing fear and anxiety about potential relapse.

#### Risk reduction health maintenance {#risk-reduction-health-maintenance}

Apps provide support for healthy lifestyle behaviors by tracking habits. However, this support is limited by a lack of interconnection between the different types of PGHD. For example, clear improvement and benefit would come from integrating information about medications and symptoms (only CancerAid provides this feature), assigning medications, questions, symptoms, and appointments to a specific HCP or support contact (only Cancer.Net provides this functionality), or providing insight on the relationship between different PGHD (only ChemoWave provides this functionality by plotting two of: recorded condition, mood, symptoms, medications, meals, water, steps, sleep, blood pressure, body temperature, heart rate, and weight). Moreover, wellbeing-related issues (e.g., social isolation and dependence) are not considered despite their known positive contribution to recovery. Overall, apps provide minimal to no support for building up an understanding of the links between behaviors and health maintenance and the positive effects they could have on reducing late effect risks or managing the negative effects of co-morbidity and poly-medication.

## Discussion {#discussion}

The presented results were discussed with a panel of experts in search of connections between functionalities and potential barriers that prevent their full adoption. The panel revised all functionalities and their specific variations, supporting our initial hypothesis about the design choices of most adopted apps and raising several concerns from cancer care specialists.

### Aims of support apps {#aims-of-support-apps}

Support apps have three purposes.

The first purpose is to support managing cancer, treatment symptoms, and side effects. Hence, the collection of cancer-related PGHD is used to provide insights in the form of analytics and trend reports. Those insights should also help HCPs catch worsening conditions in a timely manner.

The second purpose of support apps – which none of the apps we analyzed seems to be supporting – is to leverage PGHD to diagnose cancer recurrence.

The third purpose is to provide users complementary non-medical support to take charge of their care when it comes to psychological issues, physiotherapy and occupational therapy, diet and nutrition, sexual issues, managing the aftereffects of treatment (continence, stoma, and lymphoedema), education and information, physical activity, reablement and social care, finance and benefits, vocational rehabilitation, complementary therapies, and voluntary and support groups.

However, there is still reluctance by survivors to use mHealth apps, which is explored in [Subsection Trust and cultural factors](#trust-and-cultural-factors). Further, as previously mentioned in [Subsection Relation with the Cancer Pathway](#relation-with-the-cancer-care-pathway), support for these components varies from non-existent to minimal to considerable.

### Information flow {#information-flow}

We noted breakdowns in the information flow within HCPs teams and between HCPs and survivors.

The first breakdown has also been identified by Yabroff et al. [[46](#ref-46)] as the “*lack of coordinated survivorship care*”. This was also highlighted during our expert consultation; NHS services and databases are not integrated and do not communicate with each other. NHS England has been working on addressing these breakdowns using the NHS app, which was introduced in late 2022. The app allows users to access their GP records and test results which have been sent to the GP. However, the survivors we had discussions with have expressed that they were aware of the issues of the breakdown in NHS records and communications between different boards and services. They also feel there is a lack of transparency from NHS staff to the patients, which leads to complex negotiations with the NHS HCPs, specifically when survivors are not provided with their treatment plan or test results and have to, sometimes, forcefully demand them before they are provided with them. Survivors also expressed a lack of faith in the HCPs acting on information sent to them by mHealth apps, with some survivors experiencing delays in referrals from GPs back to an oncologist because the GPs do not correctly identify red flag symptoms or act in a timely manner. This breakdown in information flow is not unique to the UK or to survivors of cancer, Schroeder et al. [[47](#ref-47)] noted that HCPs do not have the time to go over the data or the ability to interpret it and that there is no support for data sharing in current workflows. Indeed, there have been efforts to de-silo electronic health records data using the FHIR standard, and for an example of this in cancer survivorship see [[48](#ref-48)].

The second breakdown emerges from our analysis; we previously mentioned that of the six apps, only one allows users to provide their support contact direct access to their PGHD; two apps allow users to export their PGHD in reports which can then be emailed or printed (and a fourth but only as a paid feature). This breakdown was also found in the literature. Thomas et al. [[32](#ref-32)] and Lu et al. [[49](#ref-49)] note how most apps do not enable users to communicate directly with their HCPs or to directly update their health records. Moreover, McGrady et al. [[33](#ref-33)] and Buneviciene et al. [[50](#ref-50)] highlight the need for mHealth apps to incorporate functionalities that leverage social support and networking to support survivors.

We conclude that the nature of this problem is both technical and organizational, which needs to be addressed through proper management of multiple channels of information and communication among patients, HCPs, and support services.

### Trust and cultural factors {#trust-and-cultural-factors}

A multitude of factors were identified during our discussions with survivors, which affect acceptance, adoption, and continuous use of mHealth apps.

#### Origin of the app {#origin-of-the-app}

Survivors expressed that they would be hesitant to use just any mHealth app because (*a*) who the app is provided by is important, e.g., if a pharmaceutical company provides the app, then the survivors would be reluctant to use it, and (*b*) who recommends the apps to them is important, e.g., an HCP or someone in their social network. This finding aligns with results from Stutjit et al. [[51](#ref-51)], who interviewed 13 Dutch cancer patients and found that the majority preferred devices associated with hospitals or had no preference – although two preferred Apple products due to aesthetics and ease of use.

Simultaneously, HCPs are hesitant to recommend apps to patients if the apps are not endorsed by the NHS or if the HCPs do not have high confidence in the apps. This result is supported by a previous study [[52](#ref-52)] where it was identified that the most important reason that UK HCPs do not recommend apps to patients is the lack of stamp of approval from the NHS, Medicines and Healthcare Products Regulatory Agency, National Institute for Health and Care Excellence, or other accrediting body. The second reason that UK HCPs do not recommend apps is the absence of studies that would demonstrate the safety or effectiveness of the app. Such hesitations are not unique to the UK – see [[53](#ref-53),[54](#ref-54)].

#### Effect on mental health {#effect-on-mental-health}

We noted that survivors were divided on using mHealth apps. On the one hand, they expressed positive opinions on PGHD analytics, which would help as a memory aid in their conversations with HCPs. HCPs have also expressed that they would find such information useful as it would help them track survivors’ worsening conditions earlier. On the other hand, survivors expressed that they do not want to be constantly reminded that they are not healthy. In the case of survivors who are in remission and beyond, they did not even consider themselves to be patients anymore. Some survivors have even expressed that they fear the use of such apps would increase their anxiety about their health, causing them to become perhaps morbidly concerned with their own health.

Stutjit et al. [[51](#ref-51)] arrived at similar conclusions under their theme of ‘burden’ where some patients expressed that constant measuring could become obsessions while others felt it would relieve some burdens and that undesired or irrelevant notifications would be barriers while others saw mHealth tools as time-saving.

#### Purpose and Functionalities of apps {#purpose-and-functionalities-of-apps}

Survivors may be reluctant to use apps that collect medical-related PGHD, however, some find using other types of mHealth apps useful to achieve other health-related goals. For example, some survivors indicated that they have successfully used apps to lose weight or exercise more. Thus, survivors who feel they are doing well or are even thriving reported that they are less reluctant to use mHealth apps for medical support but are content to use mHealth apps to support their health and have even had success with doing so. Similarly, Schroeder et al. [[47](#ref-47)] highlight the importance of patients being able to customize what, how, and when to use self-tracking tools based on their goals and changing needs. Stutjit et al [[51](#ref-51)]’s participants expressed similar sentiments when describing how and why they would use mHealth apps.

#### Personal connections with healthcare practitioners {#personal-connections-with-healthcare-practitioners}

Survivors have expressed that they feel having and maintaining personal direct relationships with their HCPs is extremely important. Kessel et al. [[55](#ref-55)] came to similar conclusions - of the 163 (out of 375) patients they surveyed who indicated that they would not use a mHealth app or not want to send data over an app, 47.2% stated one of the reasons was because they want only personal contact with physicians. Similarly, Stutjit et al.’s [[51](#ref-51)] participants highly valued the patient-doctor relationship, which digital tools cannot replace.

Moreover, there is a further divide of opinions concerning mHealth apps which provide education and information functionalities. Survivors have expressed that they would find it beneficial to access generic information about health and wellbeing but would not want to use apps for medical or cancer-specific information, as they prefer that to come from HCPs directly; a further important consideration to consider is how some information may well be detrimental to the mental health of survivors at risk of cancer recurrence.

#### Survivors’ skills {#survivors-skills}

Another factor affecting the acceptance, adoption and use of apps is that some patients lack the skills, education, and training that would allow them to adopt mHealth apps. Kessel et al. [[55](#ref-55)] found that of the 163 (out of 375) patients who indicated that they would not use an mHealth app or not want to send data over an app, 34.4% stated one of the reasons why not is that they do not have the technical skills. Two of Stutjit et al.’s [[51](#ref-51)] interviewees expressed concerns over data breaches and leaks. In our consultation, survivors commented that attending recommended training on how to be good patients and advocate for themselves was very useful for them.

#### Onerousness of manual recording and long-term usage {#onerousness-of-manual-recording-and-long-term-usage}

Survivors expressed that, while having an app that summarizes their collected PGHD is useful, they feel that manually recording PGHD is onerous and would prefer their PGHD to be collected automatically. The added value of the automated collection of PGHD is eliminating human errors - and in the case of blood pressure also eliminating white coat hypertension, although it would not be able to represent their feelings and thoughts. Survivors also expressed that they would not want to use mHealth apps long-term. Schroeder et al. [[47](#ref-47)] state that intensive self-tracking is both burdensome and unsustainable and even daunting when managing long-term conditions, and Kessel et al. [[55](#ref-55)] have reported that of the 182 patients willing to enter PGHD to an app, 72% indicated that the time needed to input PGHD should not be more than 15 minutes, and only 29.1% indicated that they would be willing to input PGHD at least once a month. Note that there was no option for surveyed patients in [[55](#ref-55)] to indicate that they would be willing to input PGHD daily; other options were every 3 months - 26.4%, related to follow-up appointments 26.4%, and when necessary 17.6%. Stutjit et al. [[51](#ref-51)] also recommend automated data collection (passive monitoring) over manual recording (active).

### Previous evaluations of self-support cancer apps {#previous-evaluations-of-self-support-cancer-apps}

Despite the limitations identified above regarding the functionalities of cancer apps, it is worth noting that some very positive outcomes concerning the short (up to two months) to medium-term benefits (2 months to 1 year) for survivors have been observed with app use. In the literature, evaluation focuses on the specific app or on the approach (meta-analysis). The first type reviews apps, either without downloading, interacting with them, or testing their quality or functionality, e.g., [[56](#ref-56),[57](#ref-57)], or by downloading them and analyzing their content, features, and quality based on varying heuristics. For example, the Agner and Braun’s ‘patient empowerment framework’ [[58](#ref-58)] was used in [[32](#ref-32)], and the mobile apps rating scale (MARS) [[59](#ref-59)] was used in [[33](#ref-33),[45](#ref-45),[49](#ref-49),[60](#ref-60)]. Specific functionalities which have been analyzed include behavior change techniques [[33](#ref-33),[45](#ref-45)], symptom-tracking functions [[49](#ref-49)], and nutrition information [[45](#ref-45)]. Meta-analyses research articles focus on the effectiveness of mHealth solutions in supporting survivors [[29](#ref-29),[50](#ref-50),[61](#ref-61),[62](#ref-62)] and HCPs [[63](#ref-63)]. Both types have shown that mHealth apps vary in aims, scope, functionalities, content, and quality. However, when not taking into consideration potentially harmful apps which try to prescribe or sell ‘cures’ to patients, these apps have the potential to provide the following benefits: (*1*) convenience, (*2*) education and information, (*3*) facilitating communications with HCPs, (*4*) social support, (*5*) recording, managing, and controlling symptoms, (*6*) mental health improvements, (*7*) better awareness of health, (*8*) better adherence to treatment, and (*9*) improved overall QoL and HRQoL.

However, current solutions do not truly address the breakdowns in care, nor do they support survivors in their long journeys of recovery and beyond. This gap is due to shortcomings in the common design choices failing, for instance, to balance the burden of data collection with practicality and value for users. Apps can be seen as an extension of the monitoring of the treatment and post-treatment phases. Current iterations have limited or no AI functionalities beyond data analytics. More importantly, the current design approach does not appeal to the actual need of survivors of cancer drastically different from patients in treatment or post-treatment monitoring.

## Re-designing cancer support {#re-designing-cancer-support}

Other studies also point toward the need to rethink the design of cancer apps [[33](#ref-33),[50](#ref-50)]. In our opinion, the broad aim of supporting survivors of cancer hides a remarkable complexity concerning the articulation of roles, responsibilities and goals of different stakeholders at the different stages during and right after treatment, during monitoring, when discharged back to GP, and afterwards. The underlying assumption is that apps can extend and scale up the cancer ward to patients’ homes, which can be acceptable for only a brief period.

The discussion with the expert panel also provided positive examples, e.g., training programs, that could guide rethinking the overall approach to supporting self-management in survivors. We consolidated both positive examples, suggestions, shortcomings of current apps and gaps in functionalities into a set of design principles to inform a new generation of apps.

The crucial lesson learned is the need to differentiate between apps integrated within the healthcare system from third-party consumer apps and, as such, the different phases of a recovery journey where the shift of responsibility moves from healthcare providers to survivors. This shift removes the conditions (not the potential benefits) of integrating self-management apps with healthcare providers (at least public ones like the NHS), demanding a different approach to re-engagement not linked to data (i.e., sending data expecting that a care professional would monitor progress and trigger a referral). A summary of the following discussion is presented in [Table 4](#table-4).

Table 4. Summary of the dimensions of pre-treatment monitoring apps and post-monitoring recovery apps. {#table-4}

| | Post-treatment monitoring app | Post-monitoringrecovery app |
| :--- | :--- | :--- |
| Target | Patients in treatment<br>Patients in monitoring | Discharged former patients |
| Duration of use | Short-term during treatment<br>Mid-term post treatment (up to 3-5 years) | Long-term use during recovery<br>Lifelong use for prevention and early detection |
| Values | Adherence to protocol<br>Monitor risk factors<br>Quality of data | Personal responsibility<br>Self-management<br>Trends |
| Aims | Timely interventions<br>Reduction of hospitalization | Facilitation of support and<br>Risk mitigation<br>Prevention |
| Ownership | Healthcare providers<br>Specialists | Patients<br>Informal caregivers |
| Scope | Quality of care | Quality of life |
| Functionalities | Alerts and reports for care professionals | Coaching life-style interventions |

#### Values {#values}

The transition out of being a patient – within a formal treatment program – involves a reformulation of roles and responsibilities and a change in values in favor of autonomy and self-responsibility. While enlisted in active treatment or during monitoring, patients are expected to adopt and act on HCPs’ directives: adherence to the treatment regime, recognition of medical expertise and the logic of clinical services dominate. However, the recovery phase involves a shift in values to independence and personal agency and choices on unnecessary matters during treatment.

The current design of apps mimics the to-down logic of healthcare services in contrast with the need of reclaiming personal control.

#### Aims {#aims}

Support to self-management involves activities that cross between different phases, from active treatment and monitoring by HCPs to dealing with day-to-day medication and lifestyle changes. Support for survivors of cancer concerns two stages: during (*a*) the post-treatment monitoring and (*b*) post-monitoring recovery. The two stages have conflicting goals. During post-treatment monitoring, the apps should facilitate timely interventions by healthcare providers. This could be achieved through, e.g., warnings set up by and with the support of caregivers on key parameters for the specific type of treatment and conditions of patients. Differently, the post-monitoring phase is not backed up by formal support from cancer specialists. As such, the data collection and warning mechanisms *cannot be acted on by the cancer services*. Instead, the support to the post-monitoring phase should focus on training users and changing focus on lifestyle and social factors that are essential in mitigating or even preventing risks of associated mental and physical health conditions like dependency, loneliness, or depression.

#### Limitations {#limitations-redesign}

Apps for personal use are disconnected from the national healthcare systems. This disconnection is first and foremost related to organizational barriers related to the accountability, responsibility, privacy and validity of such apps. This key issue is well-understood by both patients and HCPs and therefore be accounted for in the design avoiding false expectations and misunderstandings about the actual reach of apps.

#### Scope {#scope}

The need for information or expertise on cancer topics calls for the involvement of HCPs and direct reference to resources produced or sponsored by healthcare services. As such, apps are not perceived as appropriate sources for information and recommendations related to the health aspects of cancer. Differently, lifestyle-related issues are perceived to be in the legitimate scope of apps. The focus of solutions should not be predictions but on helping patients place themselves on the cancer care pathway and adapting to the survivors’ changing needs and goals. This is a core challenge for next-generation AI applications.

#### Functionalities {#functionalities-redesign}

Functionalities related to automatic data interpretation are considered untrustworthy, specifically concerning health-related issues. This negative evaluation is related to the disconnection of apps from healthcare services. Personal notes and other recordings should be connected to appointments to support communication with HCPs. Support for improving well-being and mental health should be linked to the recovery journey and the management of expectations by an adaptive user-centered, goal-directed, context-aware system. The system should also employ Just-in-Time Adaptive Intervention (JITAI) to prompt survivors to achieve their goals [[64](#ref-64),[65](#ref-65)].

### Checklist {#checklist}

Following, we provide a checklist of “should” or “should not” that researchers and professionals can use to evaluate proposed solutions and technology providers to compare their approach with existing ones.

#### General characteristics {#general-characteristics}

All cancer support apps should:

1. increase automated data collection,
2. reuse personal data already available on personal devices,
3. support customization by allowing survivors to set goals and by reducing visible functionalities,
4. adapt the type and frequency of support to the recovery and ‘activation level’ that the survivor is at by taking into consideration the Patient Activation Measures [[66](#ref-66)] and adapting JITAI approaches,
5. be user-friendly and accessible to all survivors regardless of their visual, physical, learning, or any other disabilities,
6. make explicit their adherence to data security, privacy, and other applicable laws and regulations,

All cancer support apps should not:

1. be an all-in-one solution,
2. rely on periodic prompts to collect self-reported data.

#### App for post-treatment monitoring {#app-for-post-treatment-monitoring}

These apps should be an extension of national healthcare services, integrated with both the information infrastructure and the clinical practice. Post-treatment monitoring apps should:

1. reassure survivors that the support provided is personalized,
2. reassure survivors that human contact will not be replaced,
3. connect collected PGHD and analysis to healthcare services,
4. provide access to official medical records.

Post-treatment monitoring apps should not:

1. be the exclusive modality provided for a support service.

#### App for post-treatment recovery {#app-for-post-treatment-recovery}

These apps should address self-managed recovery after being discharged from the specialist care unit and at the end of the monitoring period, with a particular focus on mental and social well-being.

Apps for post-treatment recovery should:

1. provide a comprehensive training program on self-management skills (see [Subsection Dimensions of further analysis](#analysis-of-functionalities-methodology)),
2. support low-intensity long-time use,
3. integrate and provide unified access to a variety of support services on different non-medical topics, such as going back to work or re-engaging in social activities.

Apps for post-treatment recovery should not:

1. increase time spent reflecting on health conditions,
2. provide expert information on health-related issues.

### Approach to Design and the Role of AI {#approach-to-design-and-the-role-of-ai}

The domain of healthcare is typified by complex combinations of open-ended tasks carried out in teams. As such, AI should be capable of a high degree of direct collaboration with humans [[67](#ref-67)] as its single most important key requirement for operating successfully in such environments. Conversational AI agents show promising capability for seamless and high-frequency interactions. Specifically, a specialized oncology AI agent should be capable of three types of communication about cancer [[68](#ref-68)]:

1) Patient-provider communication (i.e. between ‘patients and healthcare providers’),
2) Family communication (i.e. ‘within and among families and social networks’),
3) Mass communication (i.e. ‘across communities, populations, and the public more broadly’).

Such AI should be able to cross these types of cancer communication with the distinction between approaches to cancer treatment aimed at prevention and early detection versus those aimed at cancer care and survivors of cancer. A specific review of Conversational AI in oncology [[69](#ref-69)] highlights the potential positive impact of conversational AI in supporting survivors.

Acceptance of conversational AI in the context of cancer care is of central importance to evaluating the use of such technology in this setting. A qualitative study carried out at a Dutch radiotherapy institute [[70](#ref-70)] interviewed eight former patients and four doctors found four acceptance factors for virtual assistants:

1) performance expectancy (i.e. beliefs that using a specific technology can facilitate gains such as self-managing one’s health),
2) effort expectancy (i.e. the relative effort associated with using a specific technology),
3) social influence (i.e. the relative importance attached to the views of others regarding the use of such technology),
4) facilitating conditions (i.e. the level of resources, either organizational or technical, which could conceivably assist in the use of a technology, and which someone believes to be available).

Furthermore, the researchers analyzed self-efficacy, trust, and resistance to change, finding that only trust positively impacted intentions regarding subsequent acceptance. However, this study neglected specific considerations of survivorship.

On this last point, we highlight the specific need to account for the changes over time in needs during the recovery journey. AI could play a crucial role in customizing support and thereby better respond to the changing needs and goals of users. AI components could be used to adapt functionalities and adjust the types, duration, and intensity of support based on real progress (against a predefined protocol.

## Conclusions {#conclusions}

Cancer support apps are not new emerging technologies but are based on consolidated design, supported by a vast literature of trial studies demonstrating benefits for survivors. However, the potential impact of this type of digital health solution has not translated into wide adoption, as demonstrated by low numbers of downloads and ratings.

This viewpoint approached the underexplored issue of adoption at-scale through a novel approach. Distinct from other surveys, we conducted an in-depth analysis of the most used apps, testing their functionalities first-hand. We identified seven clusters of functionalities that were further analyzed considering (*1*) their relevance for implementing – as a reference – components from the NHS framework of cancer care and support pathways, (*2*) their potential impact on the survivors’ burden of care, and (*3*) the development of survivors’ self-management skills. With the help of a panel of experts, we identified blocking issues that are likely preventing the wider adoption of cancer-support apps. Findings and opinions were then condensed as a set of actionable design recommendations.

Among the main findings, we identified several conflicts concerning the scope of cancer apps and the expectations of both healthcare providers and survivors. These conflicts led to a recommendation about breaking down the types of apps for post-treatment monitoring and post-monitoring recovery. Worth restating is the lack of trust in apps; HCPs are reluctant to recommend apps and users are wary of the publishers of apps. A good compromise would be educating users about the presence of organizations that evaluate apps, e.g. the Organization for the Review of Care and Health Apps (ORCHA) which has different health app libraries. We then provided guidelines about the scope of these apps and how to address the issues emerging from the analysis of experts.

In summary, the next iteration of systems should connect support to recovery, by learning the required skills and notions necessary for long-term self-management and helping achieve closure through personal growth beyond the experience of cancer.

### Acknowledgements {#acknowledgements}

This viewpoint was supported by the European Union’s Horizon 2020 research and innovation program under grant agreement No 857223.

The authors thank Rachel Granger for reading a draft of the manuscript and providing feedback.

Generative AI was not used in any portion of the writing.

### Data Availability {#data-availability}

The spreadsheet reporting the full analysis of the apps’ functionalities is available from The Open University open-access repository [[71](#ref-71)].

### Conflicts of Interest {#conflicts-of-interest}

None declared.

### Abbreviations {#abbreviations}

AI: Artificial Intelligence
ASCO: American Society of Clinical Oncology
CAI: Conversational AI
GP: General practitioner
HCP: Healthcare professional
HRQoL: Health-related quality of life
JITAI: Just-in-Time Adaptive Intervention
MARS: Mobile apps rating scale
mHealth: Mobile health
ORCHA: Organization for the Review of Care and Health Apps
PGHD: Patient-generated health data
PROs: Patient Reported Outcomes
QoL: Quality of Life
SDH: Self-driven healthcare
SSM: Supported Self-Management
uHealth: Ubiquitous health

## Multimedia Appendix 1 Indicative Questions Used in Expert Consultations {#multimedia-appendix-1}

This appendix details the indicative questions referred to in the [Methodology Section](#methodology) which were used to guide the discussions with survivors and HCPs. The questions emerged from mapping the functionalities of the apps and from the further look into where the apps fall along the three dimensions presented in the [Analysis of Functionalities Subsection](#analysis-of-functionalities-methodology).

The questions are listed below:

* Why do you think there is a low uptake of apps that support cancer survivors?
* Do you see value in the described functionalities of the apps?
* Is the collection and availability of large amounts of data a positive or negative?
* Are there any missing functionalities that you would like to use?
* What is currently missing in supporting cancer survivors and how can an app assist them in moving forward?
* What can technology do to help people self-manage their health?
* For the cancer survivors:
  * Would you want to use apps that require you to input PGHD in the short, medium, and long terms? Why or why not?
  * What benefits or burdens do you see from using such apps in short, medium, and long terms?
  * How would using such apps assist you in learning what is necessary for self-management?
  * What information related to cancer would you rather only hear about from HCPs?
  * Assuming all information is available on the NHS website, would you still use an app to get information and education?
  * Would an app help you in managing your care plan and negotiating with your HCPs?
  * What do you do when you have concerns - about your health or otherwise?
  * In your experience as patients and survivors, how did you realize that you were feeling better and were capable of moving forward with your life?
  * A lot of burden of care falls on the HCPs teams:
    * how did you take control of your life after treatment and how this burden influenced you?
    * What support would you need to transition from being a patient undergoing treatment to surviving long term?
* For the HCPs:
  i. Are there PGHD that require to be immediately flagged or interpreted and quickly acted upon?
  ii. How would such apps make your jobs easier and support your patients when you are not in constant direct contact with them?

.

## References {#references}

1. <a id="ref-1"></a>NHS. Overview - Cancer. Published online October 3, 2022. Accessed March 28, 2025. https://www.nhs.uk/conditions/cancer/
2. <a id="ref-2"></a>NIH - National Cancer Institute. Cancer Statistics. Published online May 9, 2024. Accessed March 28, 2025. https://www.cancer.gov/about-cancer/understanding/statistics
3. <a id="ref-3"></a>Cancer Council. Facts and figures: Cancer statistics in Australia. Accessed November 24, 2022. https://www.cancer.org.au/cancer-information/what-is-cancer/facts-and-figures
4. <a id="ref-4"></a>JRC news. Cancer in Europe: 5 things the data tells us. Published online January 13, 2022. Accessed November 24, 2022. https://joint-research-centre.ec.europa.eu/jrc-news-and-updates/cancer-europe-5-things-data-tells-us-2022-01-13_en
5. <a id="ref-5"></a>World Health Organization. Cancer - Key facts. Published online February 3, 2022. Accessed November 30, 2022. https://www.who.int/news-room/fact-sheets/detail/cancer
6. <a id="ref-6"></a>NHS England. NHS Long Term Plan. Published online January 2019. Accessed October 31, 2022. https://www.longtermplan.nhs.uk/wp-content/uploads/2019/08/nhs-long-term-plan-version-1.2.pdf
7. <a id="ref-7"></a>Macmillan Cancer Support. Statistics fact sheet. Published online October 2022. https://www.macmillan.org.uk/dfsmedia/1a6f23537f7f4519bb0cf14c45b2a629/9468-10061/2022-cancer-statistics-factsheet
8. <a id="ref-8"></a>NHS England. Virtual wards. Accessed April 17, 2023. https://www.england.nhs.uk/virtual-wards
9. <a id="ref-9"></a>NHS England. Personalised care. Accessed April 17, 2023. https://www.england.nhs.uk/personalisedcare
10. <a id="ref-10"></a>Wakefield D, Bayly J, Selman LE, Firth AM, Higginson IJ, Murtagh FE. Patient empowerment, what does it mean for adults in the advanced stages of a life-limiting illness: A systematic review using critical interpretive synthesis. *Palliative Medicine*. 2018;32(8):1288-1304. doi:10.1177/02692163187839
11. <a id="ref-11"></a>El-Osta A, Rowe C, Majeed A. Developing a shared definition of self-driven healthcare to enhance the current healthcare delivery paradigm. *Journal of the Royal Society of Medicine*. 2022;115(11):424-428. doi:10.1177/01410768221136245
12. <a id="ref-12"></a>World Health Organization. Self-care interventions for health. Published online June 30, 2022. Accessed December 17, 2022. https://www.who.int/news-room/fact-sheets/detail/self-care-health-interventions
13. <a id="ref-13"></a>NHS England. Personalised Care Operating Model. Published online October 2018. Accessed November 28, 2022. https://www.england.nhs.uk/wp-content/uploads/2018/10/personalised-care-operating-model-2021.pdf
14. <a id="ref-14"></a>NHS England. NHS @home. https://www.england.nhs.uk/nhs-at-home/
15. <a id="ref-15"></a>National Cancer Survivorship Initiative (UK). Adult Survivorship from Concept to Innovation. Published online 2017. Accessed November 4, 2022. https://www.england.nhs.uk/improvement-hub/wp-content/uploads/sites/44/2017/11/Adult-Survivorship-from-Concept-to-Innovation.pdf
16. <a id="ref-16"></a>NHS England, NHS Improvement. *Supported Self-Management Summary Guide*. NHS England; 2020. https://www.england.nhs.uk/publication/supported-self-management-summary-guide
17. <a id="ref-17"></a>McCorkle R, Ercolano E, Lazenby M, et al. Self-management: Enabling and empowering patients living with cancer as a chronic illness. *CA: a cancer journal for clinicians*. 2011;61(1):50-62.
18. <a id="ref-18"></a>Barker I, Steventon A, Williamson R, Deeny SR. Self-management capability in patients with long-term conditions is associated with reduced healthcare utilisation across a whole health economy: cross-sectional analysis of electronic health records. *BMJ Quality & Safety*. 2018;27(12):989-999. doi:10.1136/bmjqs-2017-007635
19. <a id="ref-19"></a>Barrett M, Boyne J, Brandts J, et al. Artificial intelligence supported patient self-care in chronic heart failure: a paradigm shift from reactive to predictive, preventive and personalised care. *EPMA Journal*. 2019;10(4):445-464. doi:10.1007/s13167-019-00188-9
20. <a id="ref-20"></a>NHS England. Supported self-management: the evidence base. Accessed November 10, 2022. https://www.england.nhs.uk/personalisedcare/supported-self-management/evidence
21. <a id="ref-21"></a>Macmillan Cancer Support. The Recovery Package. Published online 2014. Accessed November 14, 2022. https://www.macmillan.org.uk/documents/aboutus/health_professionals/macvoice/sharinggoodpractice_therecoverypackage.pdf
22. <a id="ref-22"></a>Saleemi M, Anjum M, Rehman M. Ubiquitous healthcare: A systematic mapping study. *Journal of Ambient Intelligence and Humanized Computing*. Published online 2020:1-26. doi:10.1007/s12652-020-02513-x
23. <a id="ref-23"></a>Kirkova J, Davis MP, Walsh D, et al. Cancer Symptom Assessment Instruments: A Systematic Review. *Journal of Clinical Oncology*. 2006;24(9):1459-1473. doi:10.1200/JCO.2005.02.8332
24. <a id="ref-24"></a>Davis TL, DiClemente R, Prietula M. Taking mHealth forward: examining the core characteristics. *JMIR mHealth and uHealth*. 2016;4(3):e5659. doi:10.2196/mhealth.5659
25. <a id="ref-25"></a>Meyerowitz-Katz G, Ravi S, Arnolda L, Feng X, Maberly G, Astell-Burt T. Rates of Attrition and Dropout in App-Based Interventions for Chronic Disease: Systematic Review and Meta-Analysis. *J Med Internet Res*. 2020;22(9):e20283. doi:10.2196/20283
26. <a id="ref-26"></a>World Health Organization. Adherence to long-term therapies: evidence for action. Published online 2003. https://apps.who.int/iris/handle/10665/42682
27. <a id="ref-27"></a>Basch E, Deal AM, Dueck AC, et al. Overall Survival Results of a Trial Assessing Patient-Reported Outcomes for Symptom Monitoring During Routine Cancer Treatment. *JAMA*. 2017;318(2):197-198. doi:10.1001/jama.2017.7156
28. <a id="ref-28"></a>Denis F, Lethrosne C, Pourel N, et al. Randomized Trial Comparing a Web-Mediated Follow-up With Routine Surveillance in Lung Cancer Patients. *JNCI: Journal of the National Cancer Institute*. 2017;109(9). doi:10.1093/jnci/djx029
29. <a id="ref-29"></a>Sarbaz M, Monazah FM, Eslami S, Kimiafar K, Baigi SFM. Effect of mobile health interventions for side effects management in patients undergoing chemotherapy: A systematic review. *Health Policy and Technology*. 2022;11(4):100680. doi:https://doi.org/10.1016/j.hlpt.2022.100680
30. <a id="ref-30"></a>Armes J, Crowe M, Colbourne L, et al. Patients’ supportive care needs beyond the end of cancer treatment: a prospective, longitudinal survey. *Journal of Clinical Oncology*. 2009;27(36):6172-6179. doi:10.1200/JCO.2009.22.5151
31. <a id="ref-31"></a>Schmidt ME, Goldschmidt S, Hermann S, Steindorf K. Late effects, long-term problems and unmet needs of cancer survivors. *International Journal of Cancer*. 2022;151(8):1280-1290. doi:https://doi.org/10.1002/ijc.34152
32. <a id="ref-32"></a>Thomas TH, Go K, Go K, et al. Empowerment through technology: A systematic evaluation of the content and quality of mobile applications to empower individuals with cancer. *International Journal of Medical Informatics*. 2022;163:104782. doi:https://doi.org/10.1016/j.ijmedinf.2022.104782
33. <a id="ref-33"></a>McGrady ME, Schwartz LE, Noser AE, et al. Systematic Evaluation of the Behavior Change Techniques and Quality of Commercially Available Cancer Self-Management Apps. *JCO Oncology Practice*. 2023;19(2):e228-e237. doi:10.1200/OP.22.00491
34. <a id="ref-34"></a>GlobalStats S. Mobile Operating System Market Share Worldwide. Published online 2022. Accessed February 1, 2023. https://gs.statcounter.com/os-market-share/mobile/worldwide/2022
35. <a id="ref-35"></a>Shapiro M, Johnston D, Wald J, Mon D. Patient-generated health data. *RTI International, April*. Published online 2012:814.
36. <a id="ref-36"></a>ASCO. Cancer.Net Mobile. Google Play. Accessed February 1, 2023. https://play.google.com/store/apps/details?id=com.fueled.cancernet
37. <a id="ref-37"></a>Treatment Technologies & Insights, Inc. chemoWave: Cancer Health Diary. Google Play. Accessed February 1, 2023. https://play.google.com/store/apps/details?id=com.chemowave.android
38. <a id="ref-38"></a>CancerAid Pty. Ltd. CancerAid. Google Play. Accessed February 1, 2023. https://play.google.com/store/apps/details?id=au.com.canceraid
39. <a id="ref-39"></a>Vinehealth. Google Play. Accessed February 1, 2023. https://play.google.com/store/apps/details?id=vine.health
40. <a id="ref-40"></a>Health Stack LLC. My Cancer Tracker. Google Play. Accessed February 1, 2023. https://play.google.com/store/apps/details?id=com.healthstack.mycancertracker
41. <a id="ref-41"></a>Pfizer Inc. ByYourSide: Cancer Support. Google Play. https://play.google.com/store/apps/details?id=com.pfizer.uk.livingwith
42. <a id="ref-42"></a>ZenOnco Cancer Care. Google Play. Accessed February 1, 2023. https://play.google.com/store/apps/details?id=com.zenonco.cancer
43. <a id="ref-43"></a>Howell D, Mayer DK, Fielding R, et al. Management of cancer and health after the clinic visit: a call to action for self-management in cancer care. *Jnci: journal of the national cancer institute*. 2021;113(5):523-531. doi:10.1093/jnci/djaa083
44. <a id="ref-44"></a>Hui D, Bruera E. The Edmonton Symptom Assessment System 25 Years Later: Past, Present, and Future Developments. *Journal of Pain and Symptom Management*. 2017;53(3):630-643. doi:https://doi.org/10.1016/j.jpainsymman.2016.10.370
45. <a id="ref-45"></a>Keaver L, Loftus A, Quinn L. A review of iPhone and Android apps for cancer patients and survivors: assessing their quality, nutrition information and behaviour change techniques. *Journal of Human Nutrition and Dietetics*. 2021;34(3):572-584. doi:https://doi.org/10.1111/jhn.12857
46. <a id="ref-46"></a>Yabroff KR, Gansler T, Wender RC, Cullen KJ, Brawley OW. Minimizing the burden of cancer in the United States: Goals for a high-performing health care system. *CA: a cancer journal for clinicians*. 2019;69(3):166-183. doi:10.3322/caac.21556
47. <a id="ref-47"></a>Schroeder J, Karkar R, Murinova N, Fogarty J, Munson SA. Examining Opportunities for Goal-Directed Self-Tracking to Support Chronic Condition Management. *Proc ACM Interact Mob Wearable Ubiquitous Technol*. 2020;3(4). doi:10.1145/3369809
48. <a id="ref-48"></a>González-Castro L, Cal-González VM, Del Fiol G, López-Nores M. CASIDE: A data model for interoperable cancer survivorship information based on FHIR. *Journal of Biomedical Informatics*. 2021;124:103953. doi:10.1016/j.jbi.2021.103953
49. <a id="ref-49"></a>Lu DJ, Girgis M, David JM, Chung EM, Atkins KM, Kamrava M. Evaluation of Mobile Health Applications to Track Patient-Reported Outcomes for Oncology Patients: A Systematic Review. *Advances in Radiation Oncology*. 2021;6(1):100576. doi:https://doi.org/10.1016/j.adro.2020.09.016
50. <a id="ref-50"></a>Buneviciene I, Mekary RA, Smith TR, Onnela JP, Bunevicius A. Can mHealth interventions improve quality of life of cancer patients? A systematic review and meta-analysis. *Critical Reviews in Oncology/Hematology*. 2021;157:103123. doi:https://doi.org/10.1016/j.critrevonc.2020.103123
51. <a id="ref-51"></a>Stuijt DG, Van Doeveren EEM, Kos M, et al. Remote Patient Monitoring Using Mobile Health Technology in Cancer Care and Research: Patients’ Views and Preferences. *JCO Clin Cancer Inform*. 2024;(8):e2400092. doi:10.1200/CCI.24.00092
52. <a id="ref-52"></a>Leigh S, Ashall-Payne L. The role of health-care providers in mHealth adoption. *The Lancet Digital Health*. 2019;1(2):e58-e59. doi:10.1016/S2589-7500(19)30025-1
53. <a id="ref-53"></a>Kessel KA, Vogel MM, Schmidt-Graf F, Combs SE. Mobile Apps in Oncology: A Survey on Health Care Professionals’ Attitude Toward Telemedicine, mHealth, and Oncological Apps. *J Med Internet Res*. 2016;18(11):e312. doi:10.2196/jmir.6399
54. <a id="ref-54"></a>Berkowitz CM, Zullig LL, Koontz BF, Smith SK. Prescribing an App? Oncology Providers’ Views on Mobile Health Apps for Cancer Care. *JCO Clinical Cancer Informatics*. 2017;(1):1-7. doi:10.1200/CCI.17.00107
55. <a id="ref-55"></a>Kessel KA, Vogel MM, Kessel C, et al. Mobile health in oncology: a patient survey about app-assisted cancer care. *JMIR mHealth and uHealth*. 2017;5(6):e7689. doi:10.2196/mhealth.7689
56. <a id="ref-56"></a>Adam R, McMichael D, Powell D, Murchie P. Publicly available apps for cancer survivors: a scoping review. *BMJ Open*. 2019;9(9):e032510. doi:10.1136/bmjopen-2019-032510
57. <a id="ref-57"></a>Upadhyay VA, Landman AB, Hassett MJ. Landscape Analysis of Oncology Mobile Health Applications. *JCO Clinical Cancer Informatics*. 2021;(5):579-587. doi:10.1200/CCI.20.00156
58. <a id="ref-58"></a>Agner J, Braun KL. Patient empowerment: A critique of individualism and systematic review of patient perspectives. *Patient Education and Counseling*. 2018;101(12):2054-2064. doi:https://doi.org/10.1016/j.pec.2018.07.026
59. <a id="ref-59"></a>Stoyanov SR, Hides L, Kavanagh DJ, Zelenko O, Tjondronegoro D, Mani M. Mobile app rating scale: a new tool for assessing the quality of health mobile apps. *JMIR mHealth and uHealth*. 2015;3(1):e3422. doi:10.2196/mhealth.3422
60. <a id="ref-60"></a>Altmannshofer S, Flaucher M, Beierlein M, et al. A content-based review of mobile health applications for breast cancer prevention and education: Characteristics, quality and functionality analysis. *DIGITAL HEALTH*. 2024;10:20552076241234627. doi:10.1177/20552076241234627
61. <a id="ref-61"></a>Hernandez Silva E, Lawler S, Langbecker D. The effectiveness of mHealth for self-management in improving pain, psychological distress, fatigue, and sleep in cancer survivors: a systematic review. *Journal of Cancer Survivorship*. 2019;13:97-107. doi:10.1007/s11764-018-0730-8
62. <a id="ref-62"></a>Lim DSC, Kwok B, Williams P, Koczwara B. The Impact of Digital Technology on Self-Management in Cancer: Systematic Review. *JMIR Cancer*. 2023;9:e45145. doi:10.2196/45145
63. <a id="ref-63"></a>Soloe C, Burrus O, Subramanian S. The effectiveness of mHealth and eHealth tools in improving provider knowledge, confidence, and behaviors related to cancer detection, treatment, and survivorship care: a systematic review. *Journal of Cancer Education*. 2021;36:1134-1146. doi:10.1007/s13187-021-01961-z
64. <a id="ref-64"></a>Choi W, Park S, Kim D, Lim Y kyung, Lee U. Multi-Stage Receptivity Model for Mobile Just-In-Time Health Intervention. *Proc ACM Interact Mob Wearable Ubiquitous Technol*. 2019;3(2). doi:10.1145/3328910
65. <a id="ref-65"></a>Kabir KS, Kenfield SA, Van Blarigan EL, Chan JM, Wiese J. Ask the Users: A Case Study of Leveraging User-Centered Design for Designing Just-in-Time Adaptive Interventions (JITAIs). *Proc ACM Interact Mob Wearable Ubiquitous Technol*. 2022;6(2). doi:10.1145/3534612
66. <a id="ref-66"></a>NHS England. Module 1: Patient Activation Measure – implementation quick guide. Published online April 4, 2018. Accessed June 7, 2023. https://www.england.nhs.uk/wp-content/uploads/2018/04/patient-activation-measure-quick-guide.pdf
67. <a id="ref-67"></a>Kozierok R, Aberdeen J, Clark C, et al. Assessing open-ended human-computer collaboration systems: applying a hallmarks approach. *Frontiers in artificial intelligence*. 2021;4:670009. doi:https://doi.org/10.3389/frai.2021.670009
68. <a id="ref-68"></a>Conley CC, Otto AK, McDonnell GA, Tercyak KP. Multiple approaches to enhancing cancer communication in the next decade: translating research into practice and policy. *Translational Behavioral Medicine*. 2021;11(11):2018-2032. doi:10.1093/tbm/ibab089
69. <a id="ref-69"></a>Xu L, Sanders L, Li K, Chow JCL. Chatbot for Health Care and Oncology Applications Using Artificial Intelligence and Machine Learning: Systematic Review. *JMIR Cancer*. 2021;7(4):1-18. doi:10.2196/27850
70. <a id="ref-70"></a>van Bussel MJ, Odekerken–Schröder GJ, Ou C, Swart RR, Jacobs MJ. Analyzing the determinants to accept a virtual assistant and use cases among cancer patients: a mixed methods study. *BMC Health Services Research*. 2022;22(1):1-23. doi:https://doi.org/10.1186/s12913-022-08189-7
71. <a id="ref-71"></a>Antonini A, Naja I. Analysis of most used cancer mobile applications for supporting self-management. Published online May 2023. doi:10.21954/ou.rd.23177942.v1

---
references:
  - id: ref-1
    number: 1
    type: document
    title: "Overview - Cancer"
    author:
      - literal: "NHS"
    issued:
      date-parts: [[2022, 10, 3]]
    accessed:
      date-parts: [[2025, 3, 28]]
    URL: "https://www.nhs.uk/conditions/cancer/"
  - id: ref-2
    number: 2
    type: document
    title: "Cancer Statistics"
    author:
      - literal: "NIH - National Cancer Institute"
    issued:
      date-parts: [[2024, 5, 9]]
    accessed:
      date-parts: [[2025, 3, 28]]
    URL: "https://www.cancer.gov/about-cancer/understanding/statistics"
  - id: ref-3
    number: 3
    type: document
    title: "Facts and figures: Cancer statistics in Australia"
    author:
      - literal: "Cancer Council"
    publisher: "Cancer Council Australia"
    accessed:
      date-parts: [[2022, 11, 24]]
    URL: "https://www.cancer.org.au/cancer-information/what-is-cancer/facts-and-figures"
  - id: ref-4
    number: 4
    type: document
    title: "Cancer in Europe: 5 things the data tells us"
    author:
      - literal: "JRC news"
    publisher: "EU Science Hub"
    issued:
      date-parts: [[2022, 1, 13]]
    accessed:
      date-parts: [[2022, 11, 24]]
    URL: "https://joint-research-centre.ec.europa.eu/jrc-news-and-updates/cancer-europe-5-things-data-tells-us-2022-01-13_en"
  - id: ref-5
    number: 5
    type: document
    title: "Cancer - Key facts"
    author:
      - literal: "World Health Organization"
    publisher: "World Health Organization"
    issued:
      date-parts: [[2022, 2, 3]]
    accessed:
      date-parts: [[2022, 11, 30]]
    URL: "https://www.who.int/news-room/fact-sheets/detail/cancer"
  - id: ref-6
    number: 6
    type: document
    title: "NHS Long Term Plan"
    author:
      - literal: "NHS England"
    publisher: "NHS"
    issued:
      date-parts: [[2019, 1]]
    accessed:
      date-parts: [[2022, 10, 31]]
    URL: "https://www.longtermplan.nhs.uk/wp-content/uploads/2019/08/nhs-long-term-plan-version-1.2.pdf"
  - id: ref-7
    number: 7
    type: document
    title: "Statistics fact sheet"
    author:
      - literal: "Macmillan Cancer Support"
    publisher: "Macmillan Cancer Support"
    issued:
      date-parts: [[2022, 10]]
    URL: "https://www.macmillan.org.uk/dfsmedia/1a6f23537f7f4519bb0cf14c45b2a629/9468-10061/2022-cancer-statistics-factsheet"
  - id: ref-8
    number: 8
    type: document
    title: "Virtual wards"
    author:
      - literal: "NHS England"
    publisher: "NHS England"
    accessed:
      date-parts: [[2023, 4, 17]]
    URL: "https://www.england.nhs.uk/virtual-wards"
  - id: ref-9
    number: 9
    type: document
    title: "Personalised care"
    author:
      - literal: "NHS England"
    publisher: "NHS England"
    accessed:
      date-parts: [[2023, 4, 17]]
    URL: "https://www.england.nhs.uk/personalisedcare"
  - id: ref-10
    number: 10
    type: article-journal
    title: "Patient empowerment, what does it mean for adults in the advanced stages of a life-limiting illness: A systematic review using critical interpretive synthesis"
    author:
      - family: "Wakefield"
        given: "Dominique"
      - family: "Bayly"
        given: "Jo"
      - family: "Selman"
        given: "Lucy Ellen"
      - family: "Firth"
        given: "Alice M"
      - family: "Higginson"
        given: "Irene J"
      - family: "Murtagh"
        given: "Fliss EM"
    container-title: "Palliative Medicine"
    volume: "32"
    issue: "8"
    page: "1288–1304"
    DOI: "10.1177/02692163187839"
    issued:
      date-parts: [[2018]]
  - id: ref-11
    number: 11
    type: article-journal
    title: "Developing a shared definition of self-driven healthcare to enhance the current healthcare delivery paradigm"
    author:
      - family: "El-Osta"
        given: "Austen"
      - family: "Rowe"
        given: "Chris"
      - family: "Majeed"
        given: "Azeem"
    container-title: "Journal of the Royal Society of Medicine"
    volume: "115"
    issue: "11"
    page: "424–428"
    DOI: "10.1177/01410768221136245"
    issued:
      date-parts: [[2022]]
  - id: ref-12
    number: 12
    type: document
    title: "Self-care interventions for health"
    author:
      - literal: "World Health Organization"
    publisher: "World Health Organization"
    issued:
      date-parts: [[2022, 6, 30]]
    accessed:
      date-parts: [[2022, 12, 17]]
    URL: "https://www.who.int/news-room/fact-sheets/detail/self-care-health-interventions"
  - id: ref-13
    number: 13
    type: document
    title: "Personalised Care Operating Model"
    author:
      - literal: "NHS England"
    publisher: "NHS England"
    issued:
      date-parts: [[2018, 10]]
    accessed:
      date-parts: [[2022, 11, 28]]
    URL: "https://www.england.nhs.uk/wp-content/uploads/2018/10/personalised-care-operating-model-2021.pdf"
  - id: ref-14
    number: 14
    type: webpage
    title: "NHS @home"
    author:
      - literal: "NHS England"
    URL: "https://www.england.nhs.uk/nhs-at-home/"
  - id: ref-15
    number: 15
    type: document
    title: "Adult Survivorship from Concept to Innovation"
    author:
      - literal: "National Cancer Survivorship Initiative (UK)"
    publisher: "NHS England"
    issued:
      date-parts: [[2017]]
    accessed:
      date-parts: [[2022, 11, 4]]
    URL: "https://www.england.nhs.uk/improvement-hub/wp-content/uploads/sites/44/2017/11/Adult-Survivorship-from-Concept-to-Innovation.pdf"
  - id: ref-16
    number: 16
    type: report
    title: "Supported self-management Summary Guide"
    author:
      - literal: "NHS England"
      - literal: "NHS Improvement"
    publisher: "NHS England"
    issued:
      date-parts: [[2020, 3, 10]]
    URL: "https://www.england.nhs.uk/publication/supported-self-management-summary-guide"
  - id: ref-17
    number: 17
    type: article-journal
    title: "Self-management: Enabling and empowering patients living with cancer as a chronic illness"
    author:
      - family: "McCorkle"
        given: "Ruth"
      - family: "Ercolano"
        given: "Elizabeth"
      - family: "Lazenby"
        given: "Mark"
      - family: "Schulman-Green"
        given: "Dena"
      - family: "Schilling"
        given: "Lynne S"
      - family: "Lorig"
        given: "Kate"
      - family: "Wagner"
        given: "Edward H"
    container-title: "CA: a cancer journal for clinicians"
    volume: "61"
    issue: "1"
    page: "50–62"
    issued:
      date-parts: [[2011]]
  - id: ref-18
    number: 18
    type: article-journal
    title: "Self-management capability in patients with long-term conditions is associated with reduced healthcare utilisation across a whole health economy: cross-sectional analysis of electronic health records"
    author:
      - family: "Barker"
        given: "Isaac"
      - family: "Steventon"
        given: "Adam"
      - family: "Williamson"
        given: "Robert"
      - family: "Deeny"
        given: "Sarah R."
    container-title: "BMJ Quality & Safety"
    volume: "27"
    issue: "12"
    page: "989–999"
    DOI: "10.1136/bmjqs-2017-007635"
    issued:
      date-parts: [[2018]]
  - id: ref-19
    number: 19
    type: article-journal
    title: "Artificial intelligence supported patient self-care in chronic heart failure: a paradigm shift from reactive to predictive, preventive and personalised care"
    author:
      - family: "Barrett"
        given: "Matthew"
      - family: "Boyne"
        given: "Josiane"
      - family: "Brandts"
        given: "Julia"
      - family: "Rocca"
        given: "Brunner-La"
      - family: "De Maesschalck"
        given: "Lieven"
      - family: "De Wit"
        given: "Kurt"
      - family: "Dixon"
        given: "Lana"
      - family: "Eurlings"
        given: "Casper"
      - family: "Fitzsimons"
        given: "Donna"
      - family: "Golubnitschaja"
        given: "Olga"
      - literal: "others"
    container-title: "EPMA Journal"
    volume: "10"
    issue: "4"
    page: "445–464"
    DOI: "10.1007/s13167-019-00188-9"
    issued:
      date-parts: [[2019]]
  - id: ref-20
    number: 20
    type: document
    title: "Supported self-management: the evidence base"
    author:
      - literal: "NHS England"
    publisher: "NHS England"
    accessed:
      date-parts: [[2022, 11, 10]]
    URL: "https://www.england.nhs.uk/personalisedcare/supported-self-management/evidence"
  - id: ref-21
    number: 21
    type: document
    title: "The Recovery Package"
    author:
      - literal: "Macmillan Cancer Support"
    publisher: "Macmillan Cancer Support"
    issued:
      date-parts: [[2014]]
    accessed:
      date-parts: [[2022, 11, 14]]
    URL: "https://www.macmillan.org.uk/documents/aboutus/health_professionals/macvoice/sharinggoodpractice_therecoverypackage.pdf"
  - id: ref-22
    number: 22
    type: article-journal
    title: "Ubiquitous healthcare: A systematic mapping study"
    author:
      - family: "Saleemi"
        given: "Maria"
      - family: "Anjum"
        given: "Maria"
      - family: "Rehman"
        given: "Mariam"
    container-title: "Journal of Ambient Intelligence and Humanized Computing"
    page: "1–26"
    DOI: "10.1007/s12652-020-02513-x"
    issued:
      date-parts: [[2020]]
  - id: ref-23
    number: 23
    type: article-journal
    title: "Cancer Symptom Assessment Instruments: A Systematic Review"
    author:
      - family: "Kirkova"
        given: "Jordanka"
      - family: "Davis"
        given: "Mellar P."
      - family: "Walsh"
        given: "Declan"
      - family: "Tiernan"
        given: "Eoin"
      - family: "O'Leary"
        given: "Norma"
      - family: "LeGrand"
        given: "Susan B."
      - family: "Lagman"
        given: "Ruth L."
      - family: "Russell"
        given: "K. Mitchell"
    container-title: "Journal of Clinical Oncology"
    volume: "24"
    issue: "9"
    page: "1459-1473"
    DOI: "10.1200/JCO.2005.02.8332"
    issued:
      date-parts: [[2006]]
  - id: ref-24
    number: 24
    type: article-journal
    title: "Taking mHealth forward: examining the core characteristics"
    author:
      - family: "Davis"
        given: "Teaniese Latham"
      - family: "DiClemente"
        given: "Ralph"
      - family: "Prietula"
        given: "Michael"
    container-title: "JMIR mHealth and uHealth"
    volume: "4"
    issue: "3"
    page: "e5659"
    DOI: "10.2196/mhealth.5659"
    issued:
      date-parts: [[2016]]
  - id: ref-25
    number: 25
    type: article-journal
    title: "Rates of Attrition and Dropout in App-Based Interventions for Chronic Disease: Systematic Review and Meta-Analysis"
    author:
      - family: "Meyerowitz-Katz"
        given: "Gideon"
      - family: "Ravi"
        given: "Sumathy"
      - family: "Arnolda"
        given: "Leonard"
      - family: "Feng"
        given: "Xiaoqi"
      - family: "Maberly"
        given: "Glen"
      - family: "Astell-Burt"
        given: "Thomas"
    container-title: "J Med Internet Res"
    volume: "22"
    issue: "9"
    page: "e20283"
    DOI: "10.2196/20283"
    issued:
      date-parts: [[2020, 9, 29]]
  - id: ref-26
    number: 26
    type: document
    title: "Adherence to long-term therapies: evidence for action"
    author:
      - literal: "World Health Organization"
    publisher: "World Health Organization"
    issued:
      date-parts: [[2003]]
    URL: "https://apps.who.int/iris/handle/10665/42682"
  - id: ref-27
    number: 27
    type: article-journal
    title: "Overall Survival Results of a Trial Assessing Patient-Reported Outcomes for Symptom Monitoring During Routine Cancer Treatment"
    author:
      - family: "Basch"
        given: "Ethan"
      - family: "Deal"
        given: "Allison M."
      - family: "Dueck"
        given: "Amylou C."
      - family: "Scher"
        given: "Howard I."
      - family: "Kris"
        given: "Mark G."
      - family: "Hudis"
        given: "Clifford"
      - family: "Schrag"
        given: "Deborah"
    container-title: "JAMA"
    volume: "318"
    issue: "2"
    page: "197-198"
    DOI: "10.1001/jama.2017.7156"
    issued:
      date-parts: [[2017, 7, 11]]
  - id: ref-28
    number: 28
    type: article-journal
    title: "Randomized Trial Comparing a Web-Mediated Follow-up With Routine Surveillance in Lung Cancer Patients"
    author:
      - family: "Denis"
        given: "Fabrice"
      - family: "Lethrosne"
        given: "Claire"
      - family: "Pourel"
        given: "Nicolas"
      - family: "Molinier"
        given: "Olivier"
      - family: "Pointreau"
        given: "Yoann"
      - family: "Domont"
        given: "Julien"
      - family: "Bourgeois"
        given: "Hugues"
      - family: "Senellart"
        given: "Hélène"
      - family: "Trémolières"
        given: "Pierre"
      - family: "Lizée"
        given: "Thibaut"
      - family: "Bennouna"
        given: "Jaafar"
      - family: "Urban"
        given: "Thierry"
      - family: "El Khouri"
        given: "Claude"
      - family: "Charron"
        given: "Alexandre"
      - family: "Septans"
        given: "Anne-Lise"
      - family: "Balavoine"
        given: "Magali"
      - family: "Landry"
        given: "Sébastien"
      - family: "Solal-Céligny"
        given: "Philippe"
      - family: "Letellier"
        given: "Christophe"
    container-title: "JNCI: Journal of the National Cancer Institute"
    volume: "109"
    issue: "9"
    DOI: "10.1093/jnci/djx029"
    issued:
      date-parts: [[2017, 9, 1]]
    accessed:
      date-parts: [[2024, 12, 11]]
    URL: "https://academic.oup.com/jnci/article/doi/10.1093/jnci/djx029/3573360"
  - id: ref-29
    number: 29
    type: article-journal
    title: "Effect of mobile health interventions for side effects management in patients undergoing chemotherapy: A systematic review"
    author:
      - family: "Sarbaz"
        given: "Masoumeh"
      - family: "Monazah"
        given: "Fereshte Manouchehri"
      - family: "Eslami"
        given: "Saeid"
      - family: "Kimiafar"
        given: "Khalil"
      - family: "Baigi"
        given: "Seyyedeh Fatemeh Mousavi"
    container-title: "Health Policy and Technology"
    volume: "11"
    issue: "4"
    page: "100680"
    DOI: "https://doi.org/10.1016/j.hlpt.2022.100680"
    issued:
      date-parts: [[2022]]
  - id: ref-30
    number: 30
    type: article-journal
    title: "Patients' supportive care needs beyond the end of cancer treatment: a prospective, longitudinal survey"
    author:
      - family: "Armes"
        given: "Jo"
      - family: "Crowe"
        given: "Maggie"
      - family: "Colbourne"
        given: "Lynne"
      - family: "Morgan"
        given: "Helen"
      - family: "Murrells"
        given: "Trevor"
      - family: "Oakley"
        given: "Catherine"
      - family: "Palmer"
        given: "Nigel"
      - family: "Ream"
        given: "Emma"
      - family: "Young"
        given: "Annie"
      - family: "Richardson"
        given: "Alison"
    container-title: "Journal of Clinical Oncology"
    volume: "27"
    issue: "36"
    page: "6172–6179"
    DOI: "10.1200/JCO.2009.22.5151"
    issued:
      date-parts: [[2009]]
  - id: ref-31
    number: 31
    type: article-journal
    title: "Late effects, long-term problems and unmet needs of cancer survivors"
    author:
      - family: "Schmidt"
        given: "Martina E."
      - family: "Goldschmidt"
        given: "Siri"
      - family: "Hermann"
        given: "Silke"
      - family: "Steindorf"
        given: "Karen"
    container-title: "International Journal of Cancer"
    volume: "151"
    issue: "8"
    page: "1280-1290"
    DOI: "https://doi.org/10.1002/ijc.34152"
    issued:
      date-parts: [[2022]]
  - id: ref-32
    number: 32
    type: article-journal
    title: "Empowerment through technology: A systematic evaluation of the content and quality of mobile applications to empower individuals with cancer"
    author:
      - family: "Thomas"
        given: "Teresa Hagan"
      - family: "Go"
        given: "Kailey"
      - family: "Go"
        given: "Kelsey"
      - family: "McKinley"
        given: "Natalie Jane"
      - family: "Dougherty"
        given: "Kayla R."
      - family: "You"
        given: "Kai-Lin"
      - family: "Lee"
        given: "Young Ji"
    container-title: "International Journal of Medical Informatics"
    volume: "163"
    page: "104782"
    DOI: "https://doi.org/10.1016/j.ijmedinf.2022.104782"
    issued:
      date-parts: [[2022]]
  - id: ref-33
    number: 33
    type: article-journal
    title: "Systematic Evaluation of the Behavior Change Techniques and Quality of Commercially Available Cancer Self-Management Apps"
    author:
      - family: "McGrady"
        given: "Meghan E"
      - family: "Schwartz"
        given: "Laura E"
      - family: "Noser"
        given: "Amy E"
      - family: "Klages"
        given: "Kimberly L"
      - family: "Sweenie"
        given: "Rachel"
      - family: "Breen"
        given: "Gabriella"
      - family: "Ramsey"
        given: "Rachelle R"
    container-title: "JCO Oncology Practice"
    volume: "19"
    issue: "2"
    page: "e228–e237"
    DOI: "10.1200/OP.22.00491"
    issued:
      date-parts: [[2023]]
  - id: ref-34
    number: 34
    type: document
    title: "Mobile Operating System Market Share Worldwide"
    author:
      - family: "GlobalStats"
        given: "Statcounter"
    publisher: "Statcounter"
    issued:
      date-parts: [[2022]]
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://gs.statcounter.com/os-market-share/mobile/worldwide/2022"
  - id: ref-35
    number: 35
    type: article-journal
    title: "Patient-generated health data"
    author:
      - family: "Shapiro"
        given: "Michael"
      - family: "Johnston"
        given: "Douglas"
      - family: "Wald"
        given: "Jonathan"
      - family: "Mon"
        given: "Donald"
    container-title: "RTI International, April"
    page: "814"
    issued:
      date-parts: [[2012]]
  - id: ref-36
    number: 36
    type: webpage
    title: "Cancer.Net Mobile"
    author:
      - literal: "ASCO"
    container-title: "Google Play"
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://play.google.com/store/apps/details?id=com.fueled.cancernet"
  - id: ref-37
    number: 37
    type: webpage
    title: "chemoWave: Cancer Health Diary"
    author:
      - literal: "Treatment Technologies & Insights, Inc."
    container-title: "Google Play"
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://play.google.com/store/apps/details?id=com.chemowave.android"
  - id: ref-38
    number: 38
    type: webpage
    title: "CancerAid"
    author:
      - literal: "CancerAid Pty. Ltd."
    container-title: "Google Play"
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://play.google.com/store/apps/details?id=au.com.canceraid"
  - id: ref-39
    number: 39
    type: webpage
    title: "Vinehealth"
    container-title: "Google Play"
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://play.google.com/store/apps/details?id=vine.health"
  - id: ref-40
    number: 40
    type: webpage
    title: "My Cancer Tracker"
    author:
      - literal: "Health Stack LLC"
    container-title: "Google Play"
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://play.google.com/store/apps/details?id=com.healthstack.mycancertracker"
  - id: ref-41
    number: 41
    type: webpage
    title: "ByYourSide: Cancer Support"
    author:
      - literal: "Pfizer Inc."
    container-title: "Google Play"
    URL: "https://play.google.com/store/apps/details?id=com.pfizer.uk.livingwith"
  - id: ref-42
    number: 42
    type: webpage
    title: "ZenOnco Cancer Care"
    container-title: "Google Play"
    accessed:
      date-parts: [[2023, 2, 1]]
    URL: "https://play.google.com/store/apps/details?id=com.zenonco.cancer"
  - id: ref-43
    number: 43
    type: article-journal
    title: "Management of cancer and health after the clinic visit: a call to action for self-management in cancer care"
    author:
      - family: "Howell"
        given: "Doris"
      - family: "Mayer"
        given: "Deborah K"
      - family: "Fielding"
        given: "Richard"
      - family: "Eicher"
        given: "Manuela"
      - family: "Verdonck-de Leeuw"
        given: "Irma M"
      - family: "Johansen"
        given: "Christoffer"
      - family: "Soto-Perez-de-Celis"
        given: "Enrique"
      - family: "Foster"
        given: "Claire"
      - family: "Chan"
        given: "Raymond"
      - family: "Alfano"
        given: "Catherine M"
      - literal: "others"
    container-title: "Jnci: journal of the national cancer institute"
    volume: "113"
    issue: "5"
    page: "523–531"
    DOI: "10.1093/jnci/djaa083"
    issued:
      date-parts: [[2021]]
  - id: ref-44
    number: 44
    type: article-journal
    title: "The Edmonton Symptom Assessment System 25 Years Later: Past, Present, and Future Developments"
    author:
      - family: "Hui"
        given: "David"
      - family: "Bruera"
        given: "Eduardo"
    container-title: "Journal of Pain and Symptom Management"
    volume: "53"
    issue: "3"
    page: "630-643"
    DOI: "https://doi.org/10.1016/j.jpainsymman.2016.10.370"
    issued:
      date-parts: [[2017]]
  - id: ref-45
    number: 45
    type: article-journal
    title: "A review of iPhone and Android apps for cancer patients and survivors: assessing their quality, nutrition information and behaviour change techniques"
    author:
      - family: "Keaver"
        given: "Laura"
      - family: "Loftus"
        given: "Amy"
      - family: "Quinn"
        given: "Laoise"
    container-title: "Journal of Human Nutrition and Dietetics"
    volume: "34"
    issue: "3"
    page: "572-584"
    DOI: "https://doi.org/10.1111/jhn.12857"
    issued:
      date-parts: [[2021]]
  - id: ref-46
    number: 46
    type: article-journal
    title: "Minimizing the burden of cancer in the United States: Goals for a high-performing health care system"
    author:
      - family: "Yabroff"
        given: "K Robin"
      - family: "Gansler"
        given: "Ted"
      - family: "Wender"
        given: "Richard C"
      - family: "Cullen"
        given: "Kevin J"
      - family: "Brawley"
        given: "Otis W"
    container-title: "CA: a cancer journal for clinicians"
    volume: "69"
    issue: "3"
    page: "166–183"
    DOI: "10.3322/caac.21556"
    issued:
      date-parts: [[2019]]
  - id: ref-47
    number: 47
    type: article-journal
    title: "Examining Opportunities for Goal-Directed Self-Tracking to Support Chronic Condition Management"
    author:
      - family: "Schroeder"
        given: "Jessica"
      - family: "Karkar"
        given: "Ravi"
      - family: "Murinova"
        given: "Natalia"
      - family: "Fogarty"
        given: "James"
      - family: "Munson"
        given: "Sean A."
    container-title: "Proc. ACM Interact. Mob. Wearable Ubiquitous Technol."
    volume: "3"
    issue: "4"
    DOI: "10.1145/3369809"
    issued:
      date-parts: [[2020, 9]]
  - id: ref-48
    number: 48
    type: article-journal
    title: "CASIDE: A data model for interoperable cancer survivorship information based on FHIR"
    author:
      - family: "González-Castro"
        given: "Lorena"
      - family: "Cal-González"
        given: "Victoria M"
      - family: "Del Fiol"
        given: "Guilherme"
      - family: "López-Nores"
        given: "Martín"
    container-title: "Journal of Biomedical Informatics"
    volume: "124"
    page: "103953"
    DOI: "10.1016/j.jbi.2021.103953"
    issued:
      date-parts: [[2021]]
  - id: ref-49
    number: 49
    type: article-journal
    title: "Evaluation of Mobile Health Applications to Track Patient-Reported Outcomes for Oncology Patients: A Systematic Review"
    author:
      - family: "Lu"
        given: "Diana J."
      - family: "Girgis"
        given: "Mina"
      - family: "David"
        given: "John M."
      - family: "Chung"
        given: "Eric M."
      - family: "Atkins"
        given: "Katelyn M."
      - family: "Kamrava"
        given: "Mitchell"
    container-title: "Advances in Radiation Oncology"
    volume: "6"
    issue: "1"
    page: "100576"
    DOI: "https://doi.org/10.1016/j.adro.2020.09.016"
    issued:
      date-parts: [[2021]]
  - id: ref-50
    number: 50
    type: article-journal
    title: "Can mHealth interventions improve quality of life of cancer patients? A systematic review and meta-analysis"
    author:
      - family: "Buneviciene"
        given: "Inesa"
      - family: "Mekary"
        given: "Rania A."
      - family: "Smith"
        given: "Timothy R."
      - family: "Onnela"
        given: "Jukka-Pekka"
      - family: "Bunevicius"
        given: "Adomas"
    container-title: "Critical Reviews in Oncology/Hematology"
    volume: "157"
    page: "103123"
    DOI: "https://doi.org/10.1016/j.critrevonc.2020.103123"
    issued:
      date-parts: [[2021]]
  - id: ref-51
    number: 51
    type: article-journal
    title: "Remote Patient Monitoring Using Mobile Health Technology in Cancer Care and Research: Patients' Views and Preferences"
    author:
      - family: "Stuijt"
        given: "Dominique G."
      - family: "Van Doeveren"
        given: "Eva E.M."
      - family: "Kos"
        given: "Milan"
      - family: "Eversdijk"
        given: "Marijn"
      - family: "Bosch"
        given: "Jacobus J."
      - family: "Bins"
        given: "Adriaan D."
      - family: "Bak"
        given: "Marieke A.R."
      - family: "Van Oijen"
        given: "Martijn G.H."
    container-title: "JCO Clinical Cancer Informatics"
    issue: "8"
    page: "e2400092"
    DOI: "10.1200/CCI.24.00092"
    issued:
      date-parts: [[2024, 11]]
  - id: ref-52
    number: 52
    type: article-journal
    title: "The role of health-care providers in mHealth adoption"
    author:
      - family: "Leigh"
        given: "Simon"
      - family: "Ashall-Payne"
        given: "Liz"
    container-title: "The Lancet Digital Health"
    volume: "1"
    issue: "2"
    page: "e58–e59"
    DOI: "10.1016/S2589-7500(19)30025-1"
    issued:
      date-parts: [[2019]]
  - id: ref-53
    number: 53
    type: article-journal
    title: "Mobile Apps in Oncology: A Survey on Health Care Professionals’ Attitude Toward Telemedicine, mHealth, and Oncological Apps"
    author:
      - family: "Kessel"
        given: "Kerstin A"
      - family: "Vogel"
        given: "Marco Me"
      - family: "Schmidt-Graf"
        given: "Friederike"
      - family: "Combs"
        given: "Stephanie E"
    container-title: "Journal of Medical Internet Research"
    volume: "18"
    issue: "11"
    page: "e312"
    DOI: "10.2196/jmir.6399"
    issued:
      date-parts: [[2016, 11, 24]]
  - id: ref-54
    number: 54
    type: article-journal
    title: "Prescribing an App? Oncology Providers’ Views on Mobile Health Apps for Cancer Care"
    author:
      - family: "Berkowitz"
        given: "Callie M."
      - family: "Zullig"
        given: "Leah L."
      - family: "Koontz"
        given: "Bridget F."
      - family: "Smith"
        given: "Sophia K."
    container-title: "JCO Clinical Cancer Informatics"
    issue: "1"
    page: "1-7"
    DOI: "10.1200/CCI.17.00107"
    issued:
      date-parts: [[2017, 11]]
  - id: ref-55
    number: 55
    type: article-journal
    title: "Mobile health in oncology: a patient survey about app-assisted cancer care"
    author:
      - family: "Kessel"
        given: "Kerstin Anne"
      - family: "Vogel"
        given: "Marco ME"
      - family: "Kessel"
        given: "Carmen"
      - family: "Bier"
        given: "Henning"
      - family: "Biedermann"
        given: "Tilo"
      - family: "Friess"
        given: "Helmut"
      - family: "Herschbach"
        given: "Peter"
      - family: "Eisenhart-Rothe"
        given: "Rüdiger"
        non-dropping-particle: "von"
      - family: "Meyer"
        given: "Bernhard"
      - family: "Kiechle"
        given: "Marion"
      - literal: "others"
    container-title: "JMIR mHealth and uHealth"
    volume: "5"
    issue: "6"
    page: "e7689"
    DOI: "10.2196/mhealth.7689"
    issued:
      date-parts: [[2017]]
  - id: ref-56
    number: 56
    type: article-journal
    title: "Publicly available apps for cancer survivors: a scoping review"
    author:
      - family: "Adam"
        given: "Rosalind"
      - family: "McMichael"
        given: "Drew"
      - family: "Powell"
        given: "Daniel"
      - family: "Murchie"
        given: "Peter"
    container-title: "BMJ Open"
    volume: "9"
    issue: "9"
    page: "e032510"
    DOI: "10.1136/bmjopen-2019-032510"
    issued:
      date-parts: [[2019]]
  - id: ref-57
    number: 57
    type: article-journal
    title: "Landscape Analysis of Oncology Mobile Health Applications"
    author:
      - family: "Upadhyay"
        given: "Vivek A."
      - family: "Landman"
        given: "Adam B."
      - family: "Hassett"
        given: "Michael J."
    container-title: "JCO Clinical Cancer Informatics"
    issue: "5"
    page: "579-587"
    DOI: "10.1200/CCI.20.00156"
    issued:
      date-parts: [[2021, 5]]
  - id: ref-58
    number: 58
    type: article-journal
    title: "Patient empowerment: A critique of individualism and systematic review of patient perspectives"
    author:
      - family: "Agner"
        given: "Joy"
      - family: "Braun"
        given: "Kathryn L."
    container-title: "Patient Education and Counseling"
    volume: "101"
    issue: "12"
    page: "2054-2064"
    DOI: "https://doi.org/10.1016/j.pec.2018.07.026"
    issued:
      date-parts: [[2018]]
  - id: ref-59
    number: 59
    type: article-journal
    title: "Mobile app rating scale: a new tool for assessing the quality of health mobile apps"
    author:
      - family: "Stoyanov"
        given: "Stoyan R"
      - family: "Hides"
        given: "Leanne"
      - family: "Kavanagh"
        given: "David J"
      - family: "Zelenko"
        given: "Oksana"
      - family: "Tjondronegoro"
        given: "Dian"
      - family: "Mani"
        given: "Madhavan"
    container-title: "JMIR mHealth and uHealth"
    volume: "3"
    issue: "1"
    page: "e3422"
    DOI: "10.2196/mhealth.3422"
    issued:
      date-parts: [[2015]]
  - id: ref-60
    number: 60
    type: article-journal
    title: "A content-based review of mobile health applications for breast cancer prevention and education: Characteristics, quality and functionality analysis"
    author:
      - family: "Altmannshofer"
        given: "Stefanie"
      - family: "Flaucher"
        given: "Madeleine"
      - family: "Beierlein"
        given: "Milena"
      - family: "Eskofier"
        given: "Bjoern M"
      - family: "Beckmann"
        given: "Matthias W"
      - family: "Fasching"
        given: "Peter A"
      - family: "Huebner"
        given: "Hanna"
    container-title: "DIGITAL HEALTH"
    volume: "10"
    page: "20552076241234627"
    DOI: "10.1177/20552076241234627"
    issued:
      date-parts: [[2024, 1]]
  - id: ref-61
    number: 61
    type: article-journal
    title: "The effectiveness of mHealth for self-management in improving pain, psychological distress, fatigue, and sleep in cancer survivors: a systematic review"
    author:
      - family: "Hernandez Silva"
        given: "Elizabeth"
      - family: "Lawler"
        given: "Sheleigh"
      - family: "Langbecker"
        given: "Danette"
    container-title: "Journal of Cancer Survivorship"
    volume: "13"
    page: "97–107"
    DOI: "10.1007/s11764-018-0730-8"
    issued:
      date-parts: [[2019]]
  - id: ref-62
    number: 62
    type: article-journal
    title: "The Impact of Digital Technology on Self-Management in Cancer: Systematic Review"
    author:
      - family: "Lim"
        given: "Dwight Su Chun"
      - family: "Kwok"
        given: "Benedict"
      - family: "Williams"
        given: "Patricia"
      - family: "Koczwara"
        given: "Bogda"
    container-title: "JMIR Cancer"
    volume: "9"
    page: "e45145"
    DOI: "10.2196/45145"
    issued:
      date-parts: [[2023, 11, 22]]
  - id: ref-63
    number: 63
    type: article-journal
    title: "The effectiveness of mHealth and eHealth tools in improving provider knowledge, confidence, and behaviors related to cancer detection, treatment, and survivorship care: a systematic review"
    author:
      - family: "Soloe"
        given: "Cindy"
      - family: "Burrus"
        given: "Olivia"
      - family: "Subramanian"
        given: "Sujha"
    container-title: "Journal of Cancer Education"
    volume: "36"
    page: "1134–1146"
    DOI: "10.1007/s13187-021-01961-z"
    issued:
      date-parts: [[2021]]
  - id: ref-64
    number: 64
    type: article-journal
    title: "Multi-Stage Receptivity Model for Mobile Just-In-Time Health Intervention"
    author:
      - family: "Choi"
        given: "Woohyeok"
      - family: "Park"
        given: "Sangkeun"
      - family: "Kim"
        given: "Duyeon"
      - family: "Lim"
        given: "Youn-kyung"
      - family: "Lee"
        given: "Uichin"
    container-title: "Proc. ACM Interact. Mob. Wearable Ubiquitous Technol."
    volume: "3"
    issue: "2"
    DOI: "10.1145/3328910"
    issued:
      date-parts: [[2019, 6]]
    URL: "https://doi.org/10.1145/3328910"
  - id: ref-65
    number: 65
    type: article-journal
    title: "Ask the Users: A Case Study of Leveraging User-Centered Design for Designing Just-in-Time Adaptive Interventions (JITAIs)"
    author:
      - family: "Kabir"
        given: "Kazi Sinthia"
      - family: "Kenfield"
        given: "Stacey A."
      - family: "Van Blarigan"
        given: "Erin L."
      - family: "Chan"
        given: "June M."
      - family: "Wiese"
        given: "Jason"
    container-title: "Proc. ACM Interact. Mob. Wearable Ubiquitous Technol."
    volume: "6"
    issue: "2"
    DOI: "10.1145/3534612"
    issued:
      date-parts: [[2022, 7]]
  - id: ref-66
    number: 66
    type: document
    title: "Module 1: Patient Activation Measure – implementation quick guide"
    author:
      - literal: "NHS England"
    publisher: "NHS England"
    issued:
      date-parts: [[2018, 4, 4]]
    accessed:
      date-parts: [[2023, 6, 7]]
    URL: "https://www.england.nhs.uk/wp-content/uploads/2018/04/patient-activation-measure-quick-guide.pdf"
  - id: ref-67
    number: 67
    type: article-journal
    title: "Assessing open-ended human-computer collaboration systems: applying a hallmarks approach"
    author:
      - family: "Kozierok"
        given: "Robyn"
      - family: "Aberdeen"
        given: "John"
      - family: "Clark"
        given: "Cheryl"
      - family: "Garay"
        given: "Christopher"
      - family: "Goodman"
        given: "Bradley"
      - family: "Korves"
        given: "Tonia"
      - family: "Hirschman"
        given: "Lynette"
      - family: "McDermott"
        given: "Patricia L."
      - family: "Peterson"
        given: "Matthew W."
    container-title: "Frontiers in artificial intelligence"
    volume: "4"
    page: "670009"
    DOI: "https://doi.org/10.3389/frai.2021.670009"
    issued:
      date-parts: [[2021]]
  - id: ref-68
    number: 68
    type: article-journal
    title: "Multiple approaches to enhancing cancer communication in the next decade: translating research into practice and policy"
    author:
      - family: "Conley"
        given: "Claire C"
      - family: "Otto"
        given: "Amy K"
      - family: "McDonnell"
        given: "Glynnis A"
      - family: "Tercyak"
        given: "Kenneth P"
    container-title: "Translational Behavioral Medicine"
    volume: "11"
    issue: "11"
    page: "2018–2032"
    DOI: "10.1093/tbm/ibab089"
    issued:
      date-parts: [[2021, 11]]
  - id: ref-69
    number: 69
    type: article-journal
    title: "Chatbot for Health Care and Oncology Applications Using Artificial Intelligence and Machine Learning: Systematic Review"
    author:
      - family: "Xu"
        given: "Lu"
      - family: "Sanders"
        given: "Leslie"
      - family: "Li"
        given: "Kay"
      - family: "Chow"
        given: "James C L"
    container-title: "JMIR Cancer"
    volume: "7"
    issue: "4"
    page: "1-18"
    DOI: "10.2196/27850"
    issued:
      date-parts: [[2021, 11]]
  - id: ref-70
    number: 70
    type: article-journal
    title: "Analyzing the determinants to accept a virtual assistant and use cases among cancer patients: a mixed methods study"
    author:
      - family: "Bussel"
        given: "Martien JP"
        non-dropping-particle: "van"
      - family: "Odekerken–Schröder"
        given: "Gaby J."
      - family: "Ou"
        given: "Carol"
      - family: "Swart"
        given: "Rachelle R."
      - family: "Jacobs"
        given: "Maria JG"
    container-title: "BMC Health Services Research"
    volume: "22"
    issue: "1"
    page: "1–23"
    DOI: "https://doi.org/10.1186/s12913-022-08189-7"
    issued:
      date-parts: [[2022]]
  - id: ref-71
    number: 71
    type: document
    title: "Analysis of most used cancer mobile applications for supporting self-management"
    author:
      - family: "Antonini"
        given: "Alessio"
      - family: "Naja"
        given: "Iman"
    issued:
      date-parts: [[2023, 5]]
    DOI: "10.21954/ou.rd.23177942.v1"
    URL: "https://ordo.open.ac.uk/articles/dataset/Analysis_of_most_used_cancer_mobile_applications_for_supporting_self-management/23177942"