---
oai: oai:cactuspress.eu:work/2026-0001
title: "Hypertext as Social Artefact: A Case for Hyperdocumentality"
authors:
  - "Alessio Antonini"
  - "Sam Brooker"
keywords: ["Augmented Document", "Documentality", "Design Theory", "Hypertext"]
lang: "en"
date: "2026-11-30"
ai_welcome: true
---

## Introduction

If we consider written text to be a canvas, then hypertext should be considered as an architecture. This distinction helps us to understand the degrees of freedom - and expressivity - afforded by each in the creation and interpretation of augmented content. Augmentation of text, by which we mean the inclusion of paratextual or extratextual components, moves from a mono-dimensional to a multidimensional problem. This shift in perspective has consequences for our understanding of the way in which digital augmentation systems create experiences not replicable in plain text.

To understand the importance of this perspective, it is necessary to foreground two use cases for hypertext. At one extreme we have the *avant-garde* structure: an organisation which skilfully integrates the affordances of an augmentation technology with a creative vision that yields a unique artefact. Such pioneering work is neither replicable or scalable as a wider solution. Being unique, it requires a specific context and content, evidencing its own syntax and connective vernacular. It exists to service a specific function and is a perfect synthesis of form and function.

At the other extreme we have a more mainstream hypertext structure. This simple system, or amalgam of systems, reflect Ted Nelson’s description of computers as “versatile gizmos which may be turned to any purpose, in any style” (2003, p. 304)[^nelson2003] - a general purpose system designed to accommodate an array of potential affordances. Following the architectural metaphor, such utility hypertext systems are comparable to architectural standards, a way to construct an evolving space that (in the absence of oversight or an overriding vision) lends itself toward design incoherence: the only boundaries are technological.

Both cases are the result of a vernacular hypertext which rejects more stringent infrastructuring. The challenge of general-purpose hypertext is to find an approach which is both bespoke enough to allow the user to generate a document that fits their needs, but general enough to be both future proof and to integrate with existing ideas and approaches. This tension has been so far instantiated as a collective effort in identifying and structuring what can be called an ontology of links emerging from both theory and practice, i.e. a growing number of typologies.

The pull toward typologies of node and link function is a powerful one, promising an orderliness beneficial at the levels of both architecture and interoperability. A brief look at Ted Nelson’s illustrative diagram (see **Figure 1**) of a hypertext system shows that he was as interested in the affordances of nodes as he was in that of links:

![Figure 1. Ted Nelson’s visual map of a hypertext system (Nelson, 1965, p. 100)](assets/figure1.png)

*Figure 1. Ted Nelson’s visual map of a hypertext system [@nelson1965, p. 100].*

In his 1965 paper *Complex Information Processing: A File Structure for the Complex, the Changing, and the Indeterminate*, the same paper that coined the term hypertext, Nelson described knowledge as regulatable through a tripartite structure: *entries*, discrete units of information; *links*, connections between entries; *lists*, ordered sets of information [@nelson1965]. This structure has the advantage of echoing the traditional codex, a lightweight organisational logic whose flexibility befits what Nelson would later call the “rebirth of literacy” afforded by computing [@nelson1992, p. 1/4].

There are disadvantages: the flatness of this structure, described by George Landow as “the tendency of any lexia, even a converted endnote, to become equal in importance to the block of text to which it refers” [@landow1994, p. 15], does make the author’s intention less explicit. One might also point to the encyclopaedia of Denis Diderot, which placed *theology* under the same organisational branch as *philosophy*, a profoundly ideological statement which calls to mind Diderot’s own, later comments in his 1796 *Supplement to Bougainville’s ‘Voyage’* - “Watch out for the fellow who talks about putting things in order. Putting things in order always means getting other people under your control” [@diderot1796, p. 225] – and the observation of Historian David Bates that “any division and classification must be somewhat arbitrary, because the complexity of things does not lend itself to simple orders” [@bates2002, p. 15-16].

These comments are not fundamentally a criticism of hypertext, however, and the latter case serves only to show how a structure can be used subjectively. These three functions – the entry, the link, the list – represent an elegant and flexible way to organise information. The disadvantage, of course, is that this flexibility permits a unique expressiveness which, while beneficial to the individual user, makes indexing and integration challenging at best, impossible at worst. The folder structure used by most mainstream operating systems has the benefit of flexibility, for example, but anybody who has attempted to navigate a colleague’s desktop understands that flexibility does not increase ease of use.

Hypertext pioneer Randall Trigg and computer scientist Mark Weiser’s 1986 hypertext system *Textnet* engages with this problem, providing a useful object lesson on its challenges. In the opening paragraphs of their paper they offer a succinct summary of their intentions:

> “In order to take fullest advantage of the computer’s capabilities, we envision authors composing pools of text able to be organized and interconnected according to the tastes and interests of both author and reader. The computerized paper network would keep track of such pools of text and aid users in augmenting and manipulating them.” [@trigg1986, p. 2]

Concerned that existing hypertext systems were still too chaotic for use by researchers and academics, they instead begin by offering improved versions of the node. Each “digital index card” was given one of two functions: a *chunk*, which contained descriptive metadata about the piece of information under consideration; and tables of contents (*toc*), which could be used to “oversee many chunks” [@trigg1986, p. 6] by listing them in a simple index.

Concerned that users would be forced to infer the connection between chunks, however, Trigg and Weiser suggested that the meaning of links should be regulated, just as nodes were. They began with the suggestion that there are only three ways to follow a hyperlink: following an author’s train of thought, the dominant mode; *side trips*, in which tangential but not essential information is referenced, often to contextually educate the ill-informed reader; *forks*, where an argument splits in multiple directions [@trigg1986, p. 5-6]. They go on to suggest that all links be classified along similar lines: *Summary, Argument-by-Analogy, Example*, and *Continuation*, with subcategories offered for each. Commentary would be similarly labelled as *Criticism*, *Environment-Vacuum*, *Argument-Immaterial*, and *Style-Incoherent*. In doing this, much of the messy human element of writing could be elided, with knowledge structured into convenient categories.

This impulse is reasonably widespread. It can be found in Ted Nelson’s own later conclusion that there are only three types of basic relationship between information: “*origin*, the parts where elements begin; *commonality*, the sharing of elements between units; and *links*, which mark, annotate and connect portions of units” [@nelson1992, p. 6]. Paul Kahn [@kahn1991, p. 222] suggested there were just *two* kinds of association: *objective*, which derives from the text as data; and *subjective*, which derives from the interpretation of that material. Unless the connection contains nothing but clarifying data, this approach argues, it must *de facto* be subjective. Later still, Harries *et al.* write with evident frustration that links within one discipline were “different in character” to those within another [@harries2004, p. 436], thwarting efforts to create standardised reference databases. “Perhaps the best that can be hoped for,” they conclude, disillusioned, “is a general overview of citer motivations” [@harries2004, p. 441].

Specific fields have the same problem. At the Hypertext conference of 1989 Steven Derose raised concerns about the management of complex hypertext networks in Religious Studies, outlining a taxonomy of eleven link types germane to the field [@derose1989]. “Designers of hypermedia systems would do well to take these problems into account,” he concluded, “for they will probably arise in all fields, differing only in priority and guise.” Marie Laure Ryan [@ryan2006, p. 110] later identified six distinct link types used in literary hypertext fiction.

Describing previous encyclopaedic attempts to reduce knowledge to basic data elements, Trigg and Weiser argued that their system would at last “reduce redundancy” [@trigg1986, p. 18] by condensing information to its simplest form. Trigg had already offered a taxonomy of link types in his PhD Thesis (1983)[^trigg1983], which holds the honour of being the first published entirely on the subject of hypertext. He would go on to work at Xerox PARC, and in 1984 steered the development of the hugely successful Xerox *NoteCards* system.

The spirit of this approach can be found in the semantic web, the adoption of which has been driven by small, integrated commercial or intellectual communities with a shared set of organisational values. While the semantic web provides means by which meaning can be encoded into metadata, making it machine-readable, it does not address the fundamental issues of interpretation, i.e. providing a consistent relation between signs and meaning, and the background information concerning the use and consequences of interacting with them. This reductionist approach collapses context into content, and while it works for machines human interpretation requires additional levels of abstraction.

Trigg and Weiser’s own original paper concluded that “a further discussion of link types is beyond the scope of this paper” [@trigg1986, p. 6]; arguably such a discussion of link types is beyond the scope of human understanding. Beyond idealism any general framework seeking widespread usage has to contend with the problem of being either too abstract to provide meaningful assistance for purposes of integration, or too strict and specific to service the needs of a wider, non-enthusiast community.

Intuitively, stringent organisational logics provide a sense of “correctness” when based on well-defined purpose and scope. A narrower scope permits superior interoperability between works in the same domain, at the cost of more interdomain connectivity; a wider scope permits greater operability between domains, at the cost of granular connection between similar works. This scale echoes the distinction between the bespoke and utility hypertext vernacular. Bespoke hypertext is local and customisable; its idiosyncrasies and specific syntax permit complex relationships to be articulated. Utility hypertext is more impactful; it connects scholars, permits connection between domains and helps define a field: its core challenges, values, assumptions, vision. While the latter may seem more welcoming to new scholars, in practice it is the opposite: the lack of specificity means hypertext networks prove *more*, not less alienating.

Additionally, the motive for using specific platforms is rarely as simple as the mode of connectivity it offers. Consider *Twine*, for example, a tool for creating interactive fiction launched by Chris Klimas in 2009. As a technology it is significantly behind Eastgate Systems’ *Storyspace*, but has the crucial advantage of being free and open-source [@friedhoff2014, p. 8]. It is for this reason that such a large community has developed.

The hypertext community is profoundly fascinated by the aporia of defining what hypertext is: the qualities that define the link, its peculiar affordances, the forms of textuality it yields. Speculation about link typologies and investigations of their use sees the community shifting back and forth from deductive to inductive mode, between specific observations and broad generalizations. Findings are often too niche and domain-specific to fit into a grander understanding of hypertext’s affordance, while overarching typologies fail to accommodate the more esoteric uses of the hyperlink. The search for an actionable universal theory of hypertext, for the Platonic link, is a Herculean undertaking. Simultaneously the community of scholarship in hypertext is dwindling, as research shifts to focus on areas which are implementations of the hypertext paradigm.

It is the authors’ opinion that progress in the area of typology requires a change in the underlying assumptions behind hypertext, to an approach derived from media and communication studies and literary studies on authoring. A continued emphasis on textuality and materiality, on text as communication and content medium, ensures that outcomes will remain at the vernacular extremes.

This contribution proposes a novel vision of hypertext: a substantial shift in focus from text as communication and content medium to text as social artefacts and embodiment of documents. By close analysis of the way in which different communities engage with and utilise hypertext, alternative typologies better suited to a particular domain can be identified. Rather than the pursuit of Aristotelian categories, we would instead think as Ludwig Wittgenstein advised: in terms of overlapping similarities rather than essential features. This philosophy has two applications: firstly, in liberating our understanding of hypertext from formalist or essentialist categories; secondly, in allowing us to identify communities of scholarship by the way in which they adapt (and adapt to) existing hypertext systems. Such typologies would ultimately be robust enough to service a specific community, with no necessary correspondence to other existing communities of practice.

This reorientation to hypertext-as-social-artefact sees documents as publicly accessible and interpretable social structures, recognising that the different uses of text share only sparse similarity in terms of aims, strategies, duration, locations, outcomes and types of contents. The question of augmentation shifts to an exploration of assumptions about the semantics and practices of documents, grounded in social activities and supported by common interpretation mechanisms we already use in understanding the social construction of reality.

Let us put it another way. In his *Image & Logic: A Material Culture of Microphysics* [@galison1997], Professor Peter Galison explores the problem of scientists from different disciplines collaborating in a lab environment. An anti-reductionist who nonetheless advocated for interdisciplinary research, Galison described his ideal model for collaboration using the metaphor of the trading zone, borrowed from the eponymous place of mercantile exchange for Columbian peasants and landowners. In these zones an object can be successfully traded, despite holding different value to the two parties. An identical set of values is not essential, just as a divergent approach to hypertext does not undermine a sense of shared scholarship. The subdisciplines of a field, argue classicists Gregory Crane and Elli Mylonas [@crane1991], are like “the provinces of a nation”, each having its own traditions and dialects but sharing “certain basic values and interests”. We propose a formal shift from those basic values and interests to a close analysis of those unique traditions and dialects.

The most significant shift necessitated by this approach is the locus of enquiry: from hypertext as embodiment of thought to hypertext as embodiment of activity; from text as medium for communication to text as embodiment of social structure; from *hypertext* to *hyperdocument*. Such discussions necessitates a move away from metaanalysis to the organic realities of community hypertext.

The remainder of this essay explores the principle of hyperdocumentality in more detail. Section two outlines the intersection of three approaches to documentality as manifested in works on link typology, before highlighting the need for an actionable theory through an exploration of link semantics, and the various genres thereof, which emerged from the hypertext community. This section closes by proposing a multi-scale framework structuring the discussed works.

Section three offers a précis of relevant theories necessary to contextualise this new way of thinking, primarily concerning social artefacts and the role of documents in the construction of social reality. Section four presents a preliminary attempt to formulate a philosophy of augmented documents built primarily on the relation between text and hypertext, demonstrating the hyperdocumentality approach through a discussion of hypertext systems found in other disciplines. The conclusion offers final remarks about the limitations of this approach, future lines of enquiry, and the challenges of building new systems based on this paradigm.

## HyperDocumentality

David Levy suggests we can adopt (at least) three different perspectives on documents: “as artifacts, in relation to technology, and as embedded in work” [@levy1994]. The first perspective concerns documents as physical and social artefacts; the second focuses on the technology involved in the creation and distribution of documents; the third, how documents are embedded in human activities - and by extension, their use. How effectively do typologies of link address these three different approaches to the document?

In an earlier work, Steven DeRose [@derose1989] outlined a taxonomy of links based on distinctions such as implicit and explicit links, relational/inclusive (1-to-1 or 1-to-many), or vocative/retrieval (by name or by search). Whether seen as a singular artefact or several interconnected ones, DeRose's taxonomy emphasises document as technology, literally mediating the exploration and discovery of contents. A more recent work [@mason2019] provided a comprehensive overview of links as building blocks for crafting reading experiences through the manipulation of content. This work showed in practical terms how hypertext could embody the pluripotent interpretation of contents within the artefact. Such an approach greatly expands the field of remediation between author and reader provided by content technologies (Antonini & Brooker, 2020)[^antonini2020brooker]. Like others, these exemplar works focus on the intersection between two of Levy’s perspectives: on documents as technologies built on conceptual structures embedded into contents.

While this perspective seems to dominate the discourse about links, works on annotation and marginalia orient around the use of documents. In a 1998 field study on the reuse of book annotations, Catherine Marshall [@marshall1998] highlighted the importance of properly understanding how annotations are used: personal and private use, the intentionality behind the annotator. Somewhat neglected as a field of study, Mason & Bernstein [@mason2019] note their potential for richer narrative possibilities, and being a “promise to return”. This strand was developed in a recent work on marginalia [@antonini2020], which provided a framework of annotations based on the intentions of annotators/authors. These studies share the common perspective of documents as being foremost social artefacts, connecting use, technology and structures.

These differences in perspective can be understood as a matter of interscalarity between a) the expression of the work and b) its manifestation as document(s).

On one hand contents can be considered text-based manifestations [@ifla1998], mediating (successfully or otherwise) the author’s intended meaning; such ideas have origins in the earliest communication models offered by Claude Shannon and Wilbur Schramm (both 1948)[^shannon_schramm1948]. Between intention and its encoding, traditional media requires from authors the development of a specific expression, setting the angle and shaping the narrative through which readers will interact with the work. In this regard, hypertext technologies enable the embedding of this process into work, enabling the coexistence of multiple simultaneous expression opportunities through a pluripotent manifestation (the augmented text).

On the other hand, the analysis of annotations requires a focus on how a text is used, within a specific social and activity frame. In this regard, the structure of text and content mechanics have no value per se, save as an enabler or reflection of use. In this view, the discussion on typologies primarily addresses the what and how of the work. However, the issue of why, the rationale behind a specific instantiation of hypertext as content technology, is necessarily grounded in a (often hidden) assumption about a target application context: an appeal to the literary avant garde, narrative expression, scholarship etc.

It is the authors’ opinion that there is an overarching assumption connecting these ostensibly divergent approaches to typology. A narrow focus at the level of text supports in-depth analysis of link typologies, but does not accommodate the relationship between these approaches and social application.

### From Communication to the Construction of Social Reality

The social value of content can be understood through resultant action in the social sphere. In this view, hypertext holds intrinsic value as an augmentation tool to support innovative thinking and communication. Firstly, hypertext supports the embedding of conceptual structures within - and including - third party works, in a manner that benefits both the author and the reader/user. Secondly, hypertext technologies facilitate greater control over a work by introducing new structural dimensions to traditional media. These changes create a communications environment that explicitly supports a plurality of interpretative pathways and uses. This change to the way in which we interact with text has consequences for how we interact with content, and thereby how these content-actions influence the construction of social reality. The question at hand: how does hypertext augment documents in their role as social artefacts, and what impact and opportunities does document augmentation afford?

Philosopher of Language John Langshaw Austin noted that sentences were in general *performative utterances* [@austin1975] e.g. expressing an opinion (which he called *illocutionary acts*) or eliciting a reply (*perlocutionary acts* or *effects*). In both cases, a communicative *act* seeks to achieve a social *effect*, that is to say steer *opinion* or spur *action*. This view places the act of communication in the social sphere, though it does not necessarily require impact on a wider societal scale. The pursuit of social effects is frequently mitigated by the scope and scale of social actions permitted by specific communication channels and media. For those pursuing social effects, the role of text is to enable asynchronous and displaced communication that extends the scope of speech acts beyond biological limits (an idea familiar from wider studies of communication; see Chomsky, 1957; McLuhan, 1964; Derrida, 1974; Postman, 1979)[^comm_studies].

Restricting our discussion to hypertext, the inclusion of references and its structure of illocutive utterances can rightly be considered *speech acts* (a term derived from Searle, 1971)[^searle1971]. Medium plays a role in the efficacy of the illocutionary action, performance of the speech act, and subsequent perlocutionary effect on the recipient. In other words, by providing new ways to manipulate the expression of a speech act, hypertext has the potential to influence or change the *action* and thereby shape *effects*.

As anticipated, the role of documents is to *distribute* and *support* speech acts, enabling effects at a societal scale. In this view, documents are social artefacts with a recognised *role* in a given social context; this is summarised by Searle as *X acts as Y in C* [@searle1995], wherein X is an object, Y a social object and C a context. A Euro (X) represents monetary value (Y) in a cafe (C), for example. Additional support for this connection between speech acts and their role in a social context can be found in Maurizio Ferraris’ *Documentality*. In this work, the philosopher defines documents as *inscribed acts* [@ferraris2012], grounding the effect of a document in its being simultaneously a) a material trace able to be distributed and accessed in the same form by a social group, and b) a conceptual artefact based on common knowledge. In this framing, documents provide a form of stability and *ontological objectivity* [@searle1995] while still allowing a plurality of interpretations to be socially defined. In particular, the interpretation of documents ceases to be exact, being instead a field which, while delimited by the objectivity of the trace and grounded in common concepts and practices, is nonetheless able to stretch and change with time; this adaptation permits *epistemic subjectivity* [@searle1995].

At the document level, hypertext allows new forms of control and the reading of the interpretative pathways based on explicit conceptual structures, which can be shaped and manipulated to reflect a plurality of perspectives and uses. In this view, the proper rescoping of text augmentation should focus on hypertext’s plurality of interpretations - bound as they are by textual constraints and the jurisdiction of evolving concepts, ideas and application contexts - as fundamental to the use of documents. Specifically, the question becomes: how can hypertext support social action by augmenting documents as social artefacts, both material and conceptual components?

### Augmenting Documents

The previous discussion identified three key components of document augmentation: the efficacy and effects of the speech act (action), the role of a document in different contexts (role) and the negotiation of meaning based on the trace of documents (interpretation). The following section outlines the significant change in perspective yielded by this discussion.

Firstly, the semantics of augmentation should be reframed in the sphere of wider human activity, regardless of the type of speech act. Indeed, the actions of social groups have inevitable effects as a result of, part of, and/or resulting in intellectual or material activity. These activities could be predetermined by their organisational structure (e.g. an exam at the university), be the result of the interactions between different actions taken in sum (e.g. activities emerging from a complex system, such as a political process), or defined by the action itself (e.g. direct institutional actions, such as a policy document outlining social behaviours). Thus, the semantics of augmentation should be framed by the aims of the actors involved - that is to say, how do specific link typologies facilitate the achievement of an agents’ goals?

Secondly, the social sphere operates as an intraspatial network of evolving structures and groups, each with their own conceptual kernels, practices, and acknowledged facts. A document is both the result and cause of evolving social structures, taking a specific role in accordance with contexts political, cultural, temporal. For instance, a contract may operate simultaneously as a binding document for two parties, a scholarly object for a law expert, or a resource for an archivist. In this view, the question of role must be considered as a cultural affordance (a property of its relation to social process) instead of a property of the document.

Concerning the role of documents, the augmentation should operationalise an articulation of value states which the document can take. While this nexus of meaning and value can be investigated in a variety of ways, the semiotic articulation (Greimas’ square) of the values of identity and function provides a comprehensive way to connect actors and documents which should help elucidate this approach. In this context we may ask three questions: a) what the document represents in terms of identity; b) what the document allows one to do (function); c) what the document can be used for (non-identity); and d) what the document is a reflection of (not-function).

If a document has a practical or constitutive role for a social group it will likely be used differently; a national constitution, for example, is treated as permanent, permitting a hierarchical relation with other documents (note that this is distinct from being fixed; see [@levy1994]). By contrast, an operational document has a temporary or recurrent use, following a temporal logic defining its relations within a corpora; a project technical report, for example, is framed within the temporal logic of a project as an articulation of milestones and deliverables. To be understood you must consider what stage the project is reporting, both in terms of increments from previous deliverables and stepping stones to the next stage. These connections are usually expressed within the content in natural language and diagrams, at best structured through internal references (which do implement an implicit temporal logic).

Thirdly, documents by nature require the negotiation of their social meaning in the act of reconstructing social artefacts from their material or digital traces. Interpretation of documents is constrained by both the document traces (textual manifestation), by a body of concepts specific to the application context and, in some specialist domains such as the legal field, by a hierarchy of intellectual approaches. In this view, an augmented document should include mechanisms of interpretation beyond the structure of the augmented text.

In summary: the proposed approach is an attempt to reconcile critical realist and social constructivist perspectives on the document. This approach recognises and celebrates the collective efforts of the hypertext community in pursuing objective typologies, while seeking a way forward for recognising hypertext as a socially determined structure defined by a community of users. In this view, document augmentation should be addressed not prescriptively (by a system’s author) but as results of multiple and evolving negotiations with audiences, concepts and modes of use.

## Design Theories of HyperText

As a field, hypertext concerns the creation and use of artefacts within a human-machine circuit; in this regard it shares features with the wider field of Information System. Both are focused on “the intersection between knowledge of the properties of physical objects (machines) and knowledge of human behaviour” [@gregor2002]. As such, hypertext should be understood as generative, necessitating that its theories address socially constructed concepts (instead of the laws of nature) and the consequent mutability of hypertext artefacts. Hypertext as an organic, socially determined object could therefore benefit from the application of “design theories”, operationalizing its vast body of knowledge into actionable guidelines for supporting the design of new systems.

As the following section illustrates, our design theory for hypertext results from reorganization of existing knowledge, theories, and examples. From this perspective, the discussion of augmented documents presented so far addresses a gap in previous theories concerning the connection between hypertext artefacts and the construction of social reality. While the fuller reorganization of this knowledge is beyond the scope of this contribution the following section will, by following the structure of a design theory [@jones2007], provide an outline, showcasing the use of our contribution in discussing specific applications of augmented documents.

### Theories in HyperText

Theories, writes Karl Popper (1988, p. 42)[^popper1988], are human inventions - “nets designed by us to catch the world.” Different nets, however, are designed for different purposes. To that end we here employ Shirley Gregor’s theory classifications [@gregor2002] to explore generalised approaches to hypertext theory:

* **Descriptive theories** elaborate characteristics and dimensions of phenomena: they address relations; provide typologies, taxonomies and frameworks; and finally, organise commonalities found in empirical studies. *Descriptive theories* are usually the first to emerge in the study of a new phenomenon. In this view, hypertext systems and their use are new and under-explored compared to wider studies of textuality, authorship, and reading found in other media.

* **Theories for understanding** address “how” and “why” questions about an effect or result. For instance, a recent work proposed the use of the theory of first impressions to explain the difficulties we experience in distinguishing between real and fake news websites [@huang2019]. On a similar note, another work focused on so-called *stalking reading* as an emerging practice on social media, one fostered by recommender system and the ambiguities between the “public” scope of individual statements and the automatic creation of biographies outside the intentionality and control of the author [@antonini2019]. These theories are not formulated as testable propositions but can still be used to predict the result of specific choices.

* **Theories for predicting** are usually based on statistical analysis and, given a set of input factors, are able to predict an outcome without necessarily providing an explanation of the underlying mechanics. In this view, large studies on social media or web-based practices can qualify as grounding for predictive theories; in-depth requirement analysis work can also provide guidance, but is not a requirement. For instance, through a series of interviews Kitromili *et al.* [@kitromili2020] shed light on the experiences (negative and positive) of hypertext authors with different authoring tools. The small sample size is compensated for authorial insights identifying design approaches and hidden assumptions (e.g. monolithic authoring) offering predictable causes for scarce adoption.

Finally, Gregor identifies meta-level categories of explaining and predicting theories. This brings us to design theories, which address one or both of the following: a) methodologies and tools used to develop systems; b) design principles including design knowledge and decisions that are “intended to be manifested or encapsulated in the artefact”. A design theory is an articulation of these principles or methods in the form of, e.g., natural language, frameworks, demo, or diagrams; such an approach therefore has significant applications for the hypertext research community.

### Anatomy of a Design Theory

Jones & Gregor [@jones2007] identify eight components of a design theory. Drawing on existing literature and different positions taken by the hypertext community, it is possible to reframe these disparate ideas under the unifying approach of a single design theory.

* **Purpose and scope** addresses the “meta-requirements or goals that specify the type of system”. The system requirement reflects the application of the system, such as creative writing (literary fiction), facilitating local initiatives (civic tech), engagement in policy making (e-government), or remote teaching (e-learning).

* **Construct** defines the entities of interest - links, lexia, quotes, documents etc. - as a collection of defined structuring components.

* **Principles of form and function** defines the “abstract blueprint” of a system in terms of its shape and functionalities. It is in this respect that the hypertext community excels, as evidenced by decades of new and innovative hypertext systems demoed at previous conferences.

* **Artifact mutability** should provide a vision of how the design artifact will evolve over time, readapted and adopted within socio-technical systems. Mutations of digital artefacts are hard to anticipate, but we can refer to the various predictions about the impact of the hypertext paradigm and changes in ways we work and interact as evidence of engagement in this regard.

* **Testable propositions** or hypotheses about the system can be general or specific propositions about the performances of a system, adoption, or impact. For instance, the proposition “[Visual-Meta] will enable advanced functionality such as copying text and pasting it as a citation in one step” [@hegland2019] can be tested via either full functioning implementation of the system or, e.g., a wireframe prototype.

* **Justificatory knowledge** “links goals, shape, processes, and material” and sources heavily on our understanding of cognitive, behavioural, or social dynamics. Justificatory knowledge provides the *why* in the process of understanding how a system achieves its effects. In this view, knowledge derived from existing literature often requires integration in terms of revision to previous knowledge or new theories. As we will further discuss, the presented adaptation of existing theories to the new context of augmented documents fits in this category.

* **Principles of implementation** describe how “the design has brought into being a process involving agents and actions”. Processes have an important role in shaping what is elsewhere called “style” [@simon1996]. Hypertext specifically sources its *principles of implementation* from multiple sources, ranging from creative writing to design research or software engineering, in keeping with the object being a *style*. See for example the sculptural [@bernstein2002] or cinematic hypertext [@mancini2004] paradigms, or a new system offering unique or novel affordances.

* **Expository instantiation** showcases the design in a tangible or material artifact. This step helps identify hidden issues in an otherwise “theorised” design and helps demonstrate that “that the design is worth considering” [@jones2007].

As anticipated, many features of a design theory are already present in the diverse and vibrant hypertext research community, which tends to evidence design theories through the specific medium of the demo. The community has a tendency toward experimentation and the showcasing of avant garde artefacts and sui generis systems, used to communicate conceptual approaches rather than offering off-the-shelf working solutions. If there is a disadvantage to this - and arguably it is the role of the research community to innovate and offer a blueprint for future work - it is that emphasis inevitably lies more on design and vision than iteration and improvement in response to social contexts. Whether or not the community chooses to retain this emphasis - supplementing the work of more engineering-focused communities with reflection, analysis, provocation, and disruptive vision - it is worthwhile to make this emphasis conscious, and to recognise the virtue of the road less travelled.

The benefit of a design theory is its application of a hierarchy that reorganises theories, designs and design artifacts into a coherent narrative. This restructuring helps shed light on the relations between disparate contributions within the hypertext community. A design theory entails work on specific designs instantiating concept, vision, and purpose; work on design artifacts showcase the properties of that design in a specific application context. From this perspective, individual hypertext structures are designs both for subsequent works (principles of form and function) and in the form of artefacts (expository instantiations). In both cases assessment is based not on utility i.e. the number of users, but on the way in which they account for different elements of a design theory (purpose, components, justificatory knowledge).

### Design of HyperDocument Systems

The quintessence of a design theory is the assemblage of ideas, theories, facts, approaches, components, and artefacts that informs the creation of a class of solutions (designs) and applications (design artefacts). As a form of conceptual validation, we now outline a design theory of hyperdocuments using the theory of hyperdocumentality as a kernel (justificatory knowledge) and in relation to current instantiations of the hyperdocument principle.

#### Purpose and scope

The purpose of an augmented document should be supporting social activities, through giving form to and supporting the communication between social actors. Differing from the scope of Cooperative Computer Supported Work (CSCW), augmented documents should support inter-organizational activities, i.e. between actors not sharing the same protocols, tools, and hierarchical structures.

In this view, augmented documents should be a logical extension of hypertext, ideally providing a universal technology sympathetic to remediation, with a focus on activities of social relevance. In this view, the scope of an augmented document concerns not only actors, actions, and processes, but also social and contextual concepts, constraints and relations necessary to provide a form of computer-supported cultural intermediation between different subjects.

#### Construct

The augmented document instantiates a structure of actors and actions, concepts, constraints and outcomes. These constructs can be mapped as follows:

* **lexia** should represent *actions requested or carried out* (stateful lexia), as well as *constraints and concepts* (stateless lexia)
* **annotations** should represent *justification, explanations and guidance* as support of *actions and activities*
* **documents** should represent *activities requested or carried out* (stateful documents), as well *outcomes or results of previous activities* (stateless documents)
* **links** describe *structures of activity* as articulation between *actions, constraints and concepts* (inter-document links) and structures between *activities and outcomes* (intra-document links).

#### Principles of form and function

In this view, the form and function of augmented documents should implement a procedural approach to authoring rather than being descriptive of the creative work.

An augmented document has the dual function of outlining and documenting activities. As a co-authoring tool, an augmented document should provide the ability to amend and keep track of the relations between actions and status of lexia, and the activities and status of the document. In this regard, annotations should provide instructions about the criteria of completion while both lexia and document should be extended with a concept of states capturing advancement, from manual or automated user input.

In this view, an augmented document should also allow human-machine co-authoring leveraging semantic technologies, web services and AI technologies, supporting the processing of activity “logs” into document parts. Ideally, an hyperdocument system should support multi-scalar orchestration of activities while providing the flexibility to define for each scale and each task/activity a work model on a case by case basis (see **Figure 2**).

![Figure 2. Sketch of an inter-scalar system for users (A1 & A2), groups (C1 & C2) within a network.](assets/figure2.png)

*Figure 2. Sketch of an inter-scalar system for users (A1 & A2), groups (C1 & C2) within a network.*

#### Artifact mutability

In terms of mutability, the influential “Plans and Situated Actions” of Lucy Suchman (1987)[^suchman1987] provides a vision of plans that still applies to augmented documents. Suchman introduces the concept of “situated action” in opposition to a more prescriptive conception of plans: a plan is always adapted to situations, and this adaptation is the result of being embedded in specific activities. In this view, we can take Suchman’s position as a vision of augmented documents becoming reactive objects: supporting-documenting activities as they develop.

Alternatively, we see in blockchains technologies [@nakamoto2008] and “smart contracts” [@buterin2014] a different direction for augmented documents: strongly actionable and prescriptive, based on design choices focused on reliability and trust instead rather than adaptability.

#### Testable propositions

The purpose of augmented documents can be formulated in terms of testable assertions supplementing key definitions of what a hypertext *is* and what it currently *provides*. For instance, of hyperdocuments (HD) we can state the following:

* HD represent actors and actions within a partial or complete description of activities
* HD provides insights about how actions and activities should be addressed and their criteria of completion
* HD is dynamically defined from actions
* HD is a system of thought for activities and outcomes achieved with the support of hypertext systems
* HD is and produces hypertexts

#### Justificatory knowledge

As discussed, the hyperdocumentality approach attempts an explanation of how text-encoded speech acts, once inscribed into documents, can achieve effects on a societal scale, and how documents relate with the different social bodies (contexts) supporting convergent yet different uses and effects. This theoretical re-composition accounts for the justification of a change of scale in our enquiries: from text-technology as means for enhancing communication to document-technology as means for enhancing society interactions.

In this view, we identified through activities the core of a generalised hyperdocument: as material or conceptual work, enabling/generating documents which will propagate their effects.

#### Principles of implementation

Hypertext systems as software and hypertext as creative output source their implementation approaches from different fields, e.g., software engineering, design or literature, creative writing and visual arts. Accordingly, the implementation of hyperdocument systems and hypertexts should look not simply to software engineering, but also system design and design research in CSCW and Information Systems. About the “genre” of hyperdocuments, the fields of design, planning and management provide a vast range of tools and methods that can be used as blueprints.

#### Expository instantiation

Applications of these concepts are not new. For instance, computer supported work and business process management systems implement a structured connection between documents and activities, albeit with a strong focus on workflows, protocols and monitoring of the process, while the documents themselves are still mostly considered in a more traditional sense. The following section outlines the hyperdocument approach through specific examples.

One of the earliest examples of a hyperdocument, the computer calendar has evolved from enabling the coordination of meetings and events, to the integration of emails, online meeting platforms and even other integration tools. Each evolution has sought to achieve the discussed computer-supported connection between document evolution and action.

Blockchain technologies also implement a version of the augmented document - the Ledger - which is derived from the activities of multiple users. The use of blockchain has clear and visible social outcomes, e.g., financial transactions, donations and certifications, while based on a simple and reactive mechanic; triggered at request in an infinite game. We may contrast this with Smart Contracts, which adds a more articulated structure enabling compositions of activities and bi-party interactions without changing the aimless nature of blockchains.

The “Kanban” Board [@rehkopf2021], implemented by several tools for software and project management in agile teams, allows users to organize notes (tasks) in groups of activities assigned to different people that can be “archived” once completed. The orchestration of activities is supported by sharing the same board (document) and the use of shared features for giving visibility to advancements and for keeping track of the development of the single task: to-do lists, dates, priorities, categories and attachments. In contrast to blockchains, a board is not a process, but a documentation tool used to think and structure the work of a team. However, a board lifecycle is not related to a specific activity but to a team or agile cycle (involving several activities) wherein the ideal outcome is a blank board indicating all activities are complete.

Social media present an interesting case: these are hyperdocument systems focused on social interactions as a type of activity; while virtualised, these social interactions clearly have very real social effects. The question of how to use social media for work - or their practical utility - is a complex question, hard to decouple from the discussion on their side effects, e.g. the filter bubble [@pariser2011].

Cloud work environments (e.g. Google Apps, Microsoft SharePoint) implement some basic social media and Kanban functionalities (follow/notifications and assignments, pairing email) with fast chat and call mechanisms and online co-authoring. Usually these systems work for members of a single or multiple organizations; however, they implement a specific design and vision of blending documents and activities, failing to provide a platform for people to experiment and define their own models.

## Conclusions

The preceding work proposed an alternative approach to hypertext: a substantial shift in focus from text as communication and content medium, to text as social artefacts and embodiment of documents. This move to hypertext-as-social-artefact positioned documents as social structures, emphasising an exploration of documents as grounded in social activities. This movement from hypertext as embodiment of thought to hypertext as embodiment of activity - from hypertext to hyperdocument - was contextualised within a design theory of hypertext.

Hyperdocumentality is a kernel theory for augmented documents, connecting theories of communication with social artefacts, the construction of social reality, and the related impact of the specific work. By importing the concept of design theory as developed in information systems to hypertext, we are able to propose a use of design theory as language to (re)construct our knowledge of hypertext and previous contributions in a renewed context. This revised approach will have a broader impact on the research community than can be expressed in a single paper, but future work should look at unique communities of practice (hypertext in the healthcare training community, for example) and the bespoke hypertext they generate.

A potential risk in this approach is the necessary fragmentation of an already comparatively small research community, one that has in recent years struggled to draw in the same interdisciplinary engagement enjoyed in its early years. It is the authors’ opinion that the result will be quite the reverse. By emphasising research tracks and pathways which orient around hyperdocumentality - hypertext in use, the hypertext of social experience - those communities perhaps alienated by the specificity of the hypertext paradigm as seen from the outside will instead find their way in, discovering in turn the welcoming, innovative, and supportive interdisciplinary community already established.

## Acknowledgments

Acknowledgments are placed before the references. Add information about grants, awards, or other types of funding that you have received to support your research. Author can capture the grant sponsor information, by selecting the grant sponsor text and apply style ‘GrantSponsor’. After this, select grant no and apply ‘GrantNumber’ from style panel. Example of Grant sponsor: Competitive Research Programme and example of Grant no: CRP 10-2012-03.

## References
---
references:
- id: nelson1974
    type: book
    author:
      - family: Nelson
        given: T.
    title: "Computer Lib/Dream Machines"
    publisher: Self published
    issued:
      year: 1974
    URL: https://archive.org/details/computer-lib-dream-machines/page/n129/mode/2up
    accessed:
      year: 2021
      month: 5
      day: 17
- id: nelson1965
    type: paper-conference
    author:
      - family: Nelson
        given: T.
    title: "Complex information processing: a file structure for the complex, the changing and the indeterminate"
    container-title: "ACM '65: Proceedings of the 1965 20th national conference"
    page: 84-100
    issued:
      year: 1965
- id: nelson1992
    type: book
    author:
      - family: Nelson
        given: T.
    title: "Literary machines"
    publisher: Mindful Press
    publisher-place: Sausalito, CA
    issued:
      year: 1992
- id: landow1994
    type: chapter
    author:
      - family: Landow
        given: G.
    title: "What’s a Critic to Do? Critical Theory in the Age of Hypertext"
    container-title: "Hyper/Text/Theory"
    editor:
      - family: Landow
        given: George
    page: 1-50
    publisher: Johns Hopkins University Press
    publisher-place: Baltimore, MD
    issued:
      year: 1994
- id: diderot1796
    type: book
    author:
      - family: Diderot
        given: D.
    title: "Supplément Au Voyage De Bougainville"
    editor:
      - family: Levayer
        given: Francois
    publisher: Librairie Générale Française
    publisher-place: Paris
    issued:
      year: 1796
- id: bates2002
    type: chapter
    author:
      - family: Bates
        given: D.
    title: "Cartographic Aberrations: Epistemology and Order in the Encyclopedic Map"
    container-title: "Using the Encyclopédie: Ways of Knowing, Ways of Reading"
    editor:
      - family: Brewer
        given: Daniel
      - family: Hayes
        given: Julie Candler
    page: 1-20
    publisher: Voltaire Foundation
    publisher-place: Oxford
    issued:
      year: 2002
- id: trigg1986
    type: article-journal
    author:
      - family: Trigg
        given: R.
      - family: Weiser
        given: M.
    title: "TEXTNET: A Network-based Approach to Text Handling"
    container-title: "ACM Transactions on Office Information Systems"
    volume: 4
    issue: 1
    page: 1-23
    issued:
      year: 1986
- id: kahn1991
    type: chapter
    author:
      - family: Kahn
        given: P.
    title: "Linking Together Books"
    container-title: "Hypermedia and Literary Studies"
    editor:
      - family: Landow
        given: George
      - family: Delany
        given: Paul
    page: 221-256
    publisher: MIT University Press
    publisher-place: Cambridge, MA
    issued:
      year: 1991
- id: harries2004
    type: article-journal
    author:
      - family: Harries
        given: G.
    title: "Hyperlinks as a data source for science mapping"
    container-title: "Journal of Information Science"
    volume: 30
    issue: 5
    page: 436-447
    issued:
      year: 2004
- id: derose1989
    type: paper-conference
    author:
      - family: DeRose
        given: S. J.
    title: "Expanding the notion of links"
    container-title: "Proceedings of the second annual ACM conference on Hypertext"
    page: 249-257
    issued:
      year: 1989
      month: 11
- id: ryan2006
    type: book
    author:
      - family: Ryan
        given: M.-L.
    title: "Avatars of Story"
    publisher: University of Minnesota Press
    publisher-place: Minneapolis, MN
    issued:
      year: 2006
- id: friedhoff2014
    type: paper-conference
    author:
      - family: Friedhoff
        given: J.
    title: "Untangling Twine: A Platform Study"
    container-title: "DiGRA ‘13: Proceedings of the 2013 DiGRA International Conference: DeFragging Game Studies"
    publisher-place: Atlanta
    issued:
      year: 2014
- id: galison1997
    type: book
    author:
      - family: Galison
        given: P.
    title: "Image & logic: A material culture of microphysics"
    publisher: The University of Chicago Press
    publisher-place: Chicago, IL
    issued:
      year: 1997
- id: crane1991
    type: chapter
    author:
      - family: Crane
        given: G.
      - family: Mylonas
        given: E.
    title: "Ancient Materials, Modern Media"
    container-title: "Hypermedia and Literary Studies"
    editor:
      - family: Landow
        given: George
      - family: Delany
        given: Paul
    page: 205-220
    publisher: MIT University Press
    publisher-place: Cambridge, MA
    issued:
      year: 1991
- id: levy1994
    type: paper-conference
    author:
      - family: Levy
        given: D. M.
    title: "Fixed or fluid? Document stability and new media"
    container-title: "Proceedings of the 1994 ACM European conference on Hypermedia technology"
    page: 24-31
    issued:
      year: 1994
      month: 9
- id: mason2019
    type: paper-conference
    author:
      - family: Mason
        given: S.
      - family: Bernstein
        given: M.
    title: "On Links: Exercises in Style"
    container-title: "Proceedings of the 30th ACM Conference on Hypertext and Social Media"
    page: 103-110
    issued:
      year: 2019
      month: 9
- id: marshall1998
    type: paper-conference
    author:
      - family: Marshall
        given: C. C.
    title: "Toward an ecology of hypertext annotation"
    container-title: "Proceedings of the ninth ACM conference on Hypertext and hypermedia"
    page: 40-49
    issued:
      year: 1998
      month: 5
- id: antonini2020
    type: paper-conference
    author:
      - family: Antonini
        given: A.
      - family: Benatti
        given: F.
      - family: Blackburn-Daniels
        given: S.
    title: "On Links To Be: Exercises in Style# 2"
    container-title: "Proceedings of the 31st ACM Conference on Hypertext and Social Media"
    page: 27-36
    issued:
      year: 2020
      month: 7
- id: austin1975
    type: book
    author:
      - family: Austin
        given: J. L.
    title: "How to do things with words"
    volume: 88
    publisher: Oxford University Press
    issued:
      year: 1975
- id: searle1969
    type: book
    author:
      - family: Searle
        given: J. R.
    title: "Speech acts: An essay in the philosophy of language"
    publisher: Cambridge University Press
    issued:
      year: 1969
- id: searle1995
    type: book
    author:
      - family: Searle
        given: J. R.
    title: "The construction of social reality"
    publisher: The Free Press
    issued:
      year: 1995
- id: ferraris2012
    type: book
    author:
      - family: Ferraris
        given: M.
    title: "Documentality: Why it is necessary to leave traces"
    page: 1-392
    publisher: Fordham University Press
    issued:
      year: 2012
- id: gregor2002
    type: article-journal
    author:
      - family: Gregor
        given: S.
    title: "Design theory in information systems"
    container-title: "Australasian Journal of Information Systems"
    volume: 10
    issue: 1
    issued:
      year: 2002
- id: jones2007
    type: article-journal
    author:
      - family: Jones
        given: D.
      - family: Gregor
        given: S.
    title: "The anatomy of a design theory"
    container-title: "Journal of the Association for Information Systems"
    volume: 8
    issue: 5
    page: 1
    issued:
      year: 2007
- id: huang2019
    type: paper-conference
    author:
      - family: Huang
        given: D.
      - family: Zhu
        given: Y.
      - family: Mustafaraj
        given: E.
    title: "How Dependable are "First Impressions" to Distinguish between Real and Fake News Websites?"
    container-title: "Proceedings of the 30th ACM Conference on Hypertext and Social Media"
    page: 201-210
    issued:
      year: 2019
      month: 9
- id: antonini2019
    type: paper-conference
    author:
      - family: Antonini
        given: A.
      - family: Gomez Mejia
        given: G.
      - family: Lupi
        given: L.
    title: "All We Do is "Stalking" Studying New Forms of Reading in Social Networks"
    container-title: "Proceedings of the 30th ACM Conference on Hypertext and Social Media"
    page: 111-115
    issued:
      year: 2019
      month: 9
- id: kitromili2020
    type: paper-conference
    author:
      - family: Kitromili
        given: S.
      - family: Jordan
        given: J.
      - family: Millard
        given: D. E.
    title: "What Authors Think about Hypertext Authoring"
    container-title: "Proceedings of the 31st ACM Conference on Hypertext and Social Media"
    page: 9-16
    issued:
      year: 2020
      month: 7
- id: hegland2019
    type: paper-conference
    author:
      - family: Hegland
        given: F.
    title: "Visual-Meta: An approach to Surfacing Metadata"
    container-title: "Proceedings of the 2nd International Workshop on Human Factors in Hypertext"
    page: 31-33
    issued:
      year: 2019
      month: 9
- id: simon1996
    type: book
    author:
      - family: Simon
        given: H. A.
    title: "The sciences of the artificial"
    edition: "3rd edition"
    publisher: MIT Press
    publisher-place: Cambridge, MA
    issued:
      year: 1996
- id: bernstein2002
    type: paper-conference
    author:
      - family: Bernstein
        given: M.
      - family: Millard
        given: D. E.
      - family: Weal
        given: M. J.
    title: "On writing sculptural hypertext"
    container-title: "Proceedings of the thirteenth ACM conference on Hypertext and hypermedia"
    page: 65-66
    issued:
      year: 2002
      month: 6
- id: mancini2004
    type: paper-conference
    author:
      - family: Mancini
        given: C.
      - family: Shum
        given: S. B.
    title: "Towards cinematic hypertext"
    container-title: "Proceedings of the fifteenth ACM conference on Hypertext and hypermedia"
    page: 215-224
    issued:
      year: 2004
      month: 8
- id: ifla1998
    type: report
    author:
      - literal: "IFLA Study Group on the Functional Requirements for Bibliographic Records"
    title: "Functional requirements for bibliographic records: final report"
    collection-title: "UBCIM publications, new series"
    volume: 19
    number-of-pages: 136
    publisher: K.G. Saur
    publisher-place: München
    issued:
      year: 1998
    ISBN: 978-3-598-11382-6
- id: nakamoto2008
    type: article
    author:
      - family: Nakamoto
        given: S.
    title: "Bitcoin: A peer-to-peer electronic cash system"
    publisher: Manubot
    issued:
      year: 2008
- id: buterin2014
    type: report
    author:
      - family: Buterin
        given: V.
    title: "A next-generation smart contract and decentralized application platform"
    genre: "white paper"
    volume: 3
    issue: 37
    issued:
      year: 2014
- id: rehkopf2021
    type: webpage
    author:
      - family: Rehkopf
        given: M.
    title: "What is a kanban board? Learn how to build a kanban board and see examples from Atlassian and others"
    container-title: Atlassian
    URL: https://www.atlassian.com/agile/kanban/boards
    accessed:
      year: 2021
      month: 5
- id: pariser2011
    type: book
    author:
      - family: Pariser
        given: E.
    title: "The filter bubble: What the Internet is hiding from you"
    publisher: Penguin UK
    issued:
      year: 2011
---

[^nelson2003]: Ted Nelson (2003, p. 304) — cited in-text as *(2003, p.304)*, omitted from the original reference list (likely referring to *Literary Machines* or *The New Media Reader* reprint).
[^trigg1983]: Randall H. Trigg (1983), *A Network-Based Approach to Text Handling for the Online Scientific Community* (PhD thesis, University of Maryland) — cited in-text as *(1983)*, omitted from the original reference list.
[^antonini2020brooker]: Antonini & Brooker (2020) — cited in-text as *(Antonini & Brooker, 2020)*, omitted from the original reference list.
[^shannon_schramm1948]: Claude Shannon (1948), "A Mathematical Theory of Communication," *The Bell System Technical Journal*, 27(3), 379–423; and Wilbur Schramm (1948), *Communications in Modern Society*, University of Illinois Press — cited in-text as *(both 1948)*, omitted from the original reference list.
[^comm_studies]: Noam Chomsky (1957), "Logical structures in language," *American Documentation*, 8(4), 284; Marshall McLuhan (1964), *Understanding Media: The Extensions of Man*; Jacques Derrida (1974), *Of Grammatology* / "Linguistics and grammatology," *SubStance*, 4(10), 127–181; Neil Postman (1979), *Teaching as a Conserving Activity* — cited in-text as *(see Chomsky, 1957; Mcluhan, 1964; Derrida, 1974; Postman 1979)*, omitted from the original reference list.
[^searle1971]: John R. Searle (1971) — cited in-text as *(a term derived from Searle, 1971)*, omitted from the original reference list (see also Searle, 1969, *Speech Acts*).
[^popper1988]: Karl Popper (1988, p. 42) — cited in-text as *(1988, p.42)*, omitted from the original reference list (likely *The Logic of Scientific Discovery* or *Conjectures and Refutations*).
[^suchman1987]: Lucy A. Suchman (1987), *Plans and Situated Actions: The Problem of Human-Machine Communication*, Cambridge University Press — cited in-text as *(1987)*, omitted from the original reference list.
