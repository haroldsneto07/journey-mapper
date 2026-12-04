# Teresa Torres Continuous Discovery Methodology - Complete Implementation Guide

This documentation provides implementation-ready instructions for a Product Strategist AI agent to execute Teresa Torres' Continuous Discovery methodology at certified practitioner level.

---

# CORE.md - Complete Methodology

## What is Continuous Discovery?

Teresa Torres defines continuous discovery as **"at minimum, weekly touchpoints with customers by the team that's building the product where they conduct small research activities in pursuit of a desired product outcome."** This definition contains four non-negotiable components that distinguish it from traditional product management approaches.

**Weekly touchpoints** means discovery is habitual, not project-based. The team building the product engages directly—they cannot rely on secondhand research from a separate UX team. **Small research activities** replaces large-scale research phases with ongoing micro-experiments. Everything happens **in pursuit of a desired outcome**, ensuring discovery drives toward business value rather than collecting data for its own sake.

Traditional project-based discovery fails because research happens in discrete phases at the beginning and end of projects. Teams gather requirements, disappear to build, then validate at the end when it's too late to change course. Knowledge gets stale between research phases. Continuous discovery embeds research into the weekly workflow, running discovery and delivery in parallel so learning informs building in real-time.

## The Philosophy: Why Outcomes Over Outputs

The central philosophical shift in continuous discovery is measuring success by **outcomes** rather than **outputs**. Output-focused teams become "feature factories" where success means shipping features regardless of whether customers use them or business metrics improve. Teams measured by outputs build what they're told without questioning if those features are needed.

Torres distinguishes three types of outcomes, and understanding which to target is critical:

**Business outcomes** measure the health of the business—revenue, market share, customer acquisition cost, churn rate. These are typically too broad for individual product teams because too many factors influence them beyond what a single team controls.

**Product outcomes** measure changes in customer behavior or sentiment within the product—engagement rates, activation percentages, retention behaviors, satisfaction scores. **This is the correct scope for continuous discovery.** Product teams can directly influence these metrics through their work.

**Traction metrics** measure adoption of a single feature—button clicks, feature usage counts. These are too narrow because you can have a happy customer who never uses that specific feature.

The test for a good outcome: **"Is it possible to have a happy customer who never uses that feature?"** If yes, the outcome is too feature-specific.

## The Discovery Trio Concept

The discovery trio consists of a **Product Manager**, **Designer**, and **Software Engineer** (typically Tech Lead) working together on discovery activities. This composition creates three essential lenses:

The Product Manager brings the **viability lens**—Is this good for the business? Will this work within our constraints? Does this align with strategy?

The Designer brings the **desirability lens**—Do customers want this? Does this solve a real problem? Will customers understand and adopt this?

The Software Engineer brings the **feasibility lens**—Can we build this? What technical constraints exist? What's the level of effort?

Torres emphasizes: **"Designating one person as the 'voice of the customer' gives that person too much power in a team decision-making model. The goal is for all team members to be the voice of the customer."** When all three roles hear customer stories directly, they build shared understanding and reduce opinion battles.

The trio can expand to a quad or quint when specific expertise is needed—adding a data scientist for ML products, a user researcher for research-heavy efforts, or a product marketing manager for go-to-market concerns. However, Torres warns that once you exceed five people, decision-making velocity suffers.

---

## Opportunity Solution Trees - Complete Guide

The Opportunity Solution Tree (OST) is the core visual framework connecting business needs to customer value through a four-level hierarchy.

### The Four Levels

```
OUTCOME (Business need / metric to impact)
    ↓
OPPORTUNITIES (Customer needs, pain points, desires)
    ↓
SOLUTIONS (Products, features, services that address opportunities)
    ↓
ASSUMPTION TESTS (Experiments to validate solutions)
```

### Level 1: Defining a Clear, Measurable Outcome

The outcome sits at the top of the tree representing how the team creates business value. A well-defined outcome has these characteristics:

- **Measurable and quantifiable** with a specific metric
- **Within the team's span of control** (not dependent on other teams)
- **Connected to business strategy** and revenue model
- **Spans features** (not tied to a single feature's success)
- **Has both direction and target** (e.g., "Increase first-time activation from 22% to 25%")

**Example outcome for a B2B SaaS product:** "Increase 30-day trial-to-paid conversion rate from 12% to 18%"

**Example outcome for a healthcare compliance product:** "Reduce time-to-compliance-certification from 6 months to 3 months"

Common outcome mistakes include setting outputs disguised as outcomes ("Launch an Android app" vs. "Increase mobile engagement"), giving teams outcomes outside their control, or setting traction metrics as the primary outcome.

### Level 2: The Opportunity Space

An opportunity is an **unmet customer need, pain point, or desire**—a gap where the team can create value. Torres uses "opportunity" rather than "problem" because products don't just fix problems. Disneyland entertains, ice cream is delicious, mountain biking is fun—these address desires, not problems.

**The critical distinction between opportunities and solutions:**

| Opportunities | Solutions |
|---------------|-----------|
| I'm hungry | Order takeout |
| I don't know what to eat | Go to a restaurant |
| I don't have time to cook | Subscribe to meal prep |
| I want something healthy | Use a calorie-tracking app |

**Test for disguised solutions:** Ask "Is there more than one way to address this?" If the answer is no, it's likely a solution disguised as an opportunity. "I want to go out to eat" only has one solution (going to a restaurant), so it's a solution. "I don't have time to cook" has many possible solutions, so it's an opportunity.

**Structuring the opportunity space with parent-child relationships:**

Opportunities should be organized hierarchically. Top-level opportunities represent key moments from the customer's experience map. Child opportunities represent specific needs within each moment. Siblings are opportunities at the same level of specificity.

For example, if your outcome is "Increase email engagement," your opportunity structure might look like:

```
├── Opportunity: Checking email on mobile is frustrating
│   ├── Child: Screen is too small to read long emails
│   ├── Child: Attachments are hard to view
│   └── Child: I can't respond quickly when walking
├── Opportunity: I miss important emails
│   ├── Child: Promotional emails bury important ones
│   └── Child: I don't check email frequently enough
```

**How to discover opportunities (not assume them):**

Opportunities must come from customer interviews, not team brainstorming. Torres warns: **"When we generate opportunities off the top of our heads, we bring our own biases and half-truths into the picture. We don't want to waste time addressing opportunities that aren't real. When we limit opportunities to just those we hear in customer interviews, we guarantee we are working on real unmet customer needs."**

Feature requests, sales feedback, and support tickets can inspire what to explore in interviews, but they lack context. The interview provides the full story that helps you understand the opportunity correctly.

### Level 3: Brainstorming Solutions Without Commitment

A solution can be a product, feature, service, workflow, process, or documentation—anything offered to address a known opportunity. Key principles for the solution space:

**Generate at minimum 3 solutions per target opportunity before committing.** Decision-making research shows that compare-and-contrast decisions yield better outcomes than "whether or not" decisions. When you only have one solution, you ask "Is this good?" which is hard to answer. When you have three solutions, you ask "Which is best?" which is much easier to answer.

**Match small solutions to single opportunities.** Large solutions that address multiple opportunities are harder to deliver continuously and harder to learn from. Small, focused solutions enable rapid iteration.

**Don't filter ideas prematurely.** At the solution brainstorming stage, quantity matters more than quality. Wild ideas might contain a kernel that leads to breakthrough solutions.

### Level 4: Assumption Testing Before Building

Every solution contains assumptions—beliefs that must be true for the solution to succeed. Before building, teams identify and test the riskiest assumptions. The five categories of assumptions:

**Desirability assumptions:** Will customers want this? Will they be willing to do what's required to get value from it?

**Viability assumptions:** Will this solution be good for our business? Will it drive the outcome we're pursuing?

**Feasibility assumptions:** Can we build this? Do we have the technical capability and resources?

**Usability assumptions:** Can customers find it, understand it, and use it successfully?

**Ethical assumptions:** Is there potential harm in building this solution? Who might be negatively affected?

---

## The Weekly Cadence

### What Discovery Teams Do Each Week

A functioning discovery team maintains six core weekly activities:

**Customer interviews:** At minimum, one interview per week. The team (not a researcher) conducts these interviews together.

**Interview synthesis:** Immediately after each interview, the trio creates an interview snapshot—a one-page summary capturing quick facts, a memorable quote, an experience map, and opportunities discovered.

**Tree updates:** Every 3-4 interviews, update the opportunity space. If interviewing weekly, this means roughly monthly updates to the OST structure.

**Solution brainstorming:** Regularly generate new solution ideas for the target opportunity, maintaining at least 3 active solutions under consideration.

**Assumption testing:** Run small experiments on the riskiest assumptions. Teams practicing continuous discovery can test **10-20 ideas per week** using rapid assumption tests.

**Stakeholder communication:** Share progress through interview snapshots, OST updates, and experiment results.

### Interview Cadence Recommendations

Start with monthly interviews, build to weekly. Some mature teams interview daily when their release cadence supports it. Torres advises: **"Match the feedback cycle to your delivery cadence."**

For sustainable interviewing, automate recruitment by building it into your product (trigger surveys during use, use scheduling software), enlisting customer-facing colleagues (ask to join 5 minutes at the end of existing sales calls), or creating a customer advisory board where each participant is interviewed once monthly.

**Time allocation per interview:**
- Book a 45-minute calendar slot
- 20-30 minutes for the actual interview
- 15-20 minutes immediately after for creating the interview snapshot with the trio

### When to Update the Tree

Update the opportunity space every 3-4 customer interviews. This cadence prevents over-indexing on a single interview while maintaining momentum.

Start a new tree only when the directional outcome changes. If you shift from "increase activation" to "reduce churn," that's a new tree. If your target just changes from 25% to 30%, keep the same tree.

---

## Working with Stakeholders

### Getting Buy-In for Continuous Discovery

Torres' golden rule for organizational change: **"Meet people where they are."** This means different starting strategies depending on organizational context:

**For feature factories** (project funding, 12-month roadmaps, measured by output): Don't demand to talk to customers. Start with **identifying hidden assumptions** via story mapping. This requires no customer access and meets output-focused organizations where they are.

**For organizations in the messy middle** (new to OKRs, forming trios but with limiting beliefs): Start with **interviewing customers together as a trio**. This creates shared understanding and builds a "bright spot" that can inspire other teams.

**For organizations reverting to old habits** (regression under stress): **Show your work** extensively. Share interview snapshots broadly, make the OST visible, communicate the learning journey rather than just conclusions.

### Managing Requests That Bypass Discovery

When a stakeholder presents a feature request as a mandate, use collaborative inquiry rather than resistance:

1. Express interest: "That sounds like a great idea! We can definitely explore that."
2. Then ask discovery questions:
   - "When we build it, what problem will this solve for our customers?"
   - "How will we know it was successful? What will we measure?"
   - "What other ideas did you consider before deciding on this one?"
   - "Can our team explore some other ways we might solve this problem?"

**Story map the idea with the stakeholder.** Walk through each step users must take to get value. Often ideas fall apart during story mapping when the complexity becomes visible. If the idea survives, ask the stakeholder to weigh it against current work—they own the tradeoff decision.

Torres accepts that priorities sometimes change: **"There will always be times when a stakeholder changes our priorities. That's a fact of life. But it's our job to make sure our stakeholders know what they are giving up in exchange."**

### Showing Value of Discovery Work

Avoid common sharing mistakes: emailing interview recordings (no one listens), sending pages of notes (no one reads), preparing research decks (no one attends), only sharing supporting evidence (no one believes).

Instead, lead with conclusions but show the path. Use visual artifacts (OST, experience maps) rather than text. Co-create with stakeholders—bring them into the thinking process. Share incrementally through weekly interview snapshots rather than quarterly reports.

The OST itself serves as a stakeholder management tool. It shows how the team plans to reach the outcome, exposes decision points and rationale, is built on customer feedback (making it defensible), and allows stakeholders to engage at their appropriate level.

---

# interview-techniques.md - Customer Interviews Deep Dive

## The Story-Based Interview Technique

The purpose of a customer interview in continuous discovery is to **discover opportunities**—unmet customer needs, pain points, and desires. Customer interviews are NOT for validating solutions; assumption tests serve that purpose.

### Why Never Ask "Would You Use X?"

Three cognitive biases make hypothetical questions unreliable:

**Social desirability bias:** Customers want to be nice. They'll say positive things about your ideas regardless of their real intentions.

**Aspirational self-bias:** When asked about future behavior, people evaluate based on their idealized self, not their actual self. They genuinely believe they'll use the gym membership they'll abandon in February.

**System 1 vs. System 2 thinking:** Direct questions trigger fast, intuitive, error-prone responses rather than deliberate, accurate thinking.

Torres explains: **"When I ask you if you would use my product or service, you might believe that you'll use my hypothetical future product. You might genuinely want to. But that doesn't mean that you will—no matter how excited about it you are."**

### Research Questions vs. Interview Questions

**Research questions** are what you want to learn:
- What do customers like to watch?
- Where do they watch?
- How often do they use streaming services?

**Interview questions** are what you actually ask:
- "Tell me about the last time you watched streaming entertainment."
- "Tell me about the last time you chose a new show to watch."

**Never ask research questions directly.** Always translate them into story prompts about specific past behavior.

### The Story Excavation Method

Start with one request using this format:

> **"Tell me about the last time you [relevant behavior]..."**

Scope the prompt to match your outcome:

| Scope Level | Example Prompt |
|-------------|----------------|
| Broad discovery | "Tell me about the last time you did something fun." |
| Product-specific | "Tell me about the last time you used [product]." |
| Team-specific | "Tell me about the last time you [team's domain action]." |
| Feature-specific | "Tell me about the last time you [feature-related action]." |

**For B2B SaaS:** "Tell me about the last time you onboarded a new customer."

**For healthcare compliance:** "Tell me about the last time you prepared for a compliance audit."

## Probing Techniques

When someone responds to your story prompt with a short answer like "It was last night after dinner," use excavation techniques to get the full story:

**Temporal prompts** follow the chronological sequence:
- "What happened first?"
- "Then what happened?"
- "What happened next?"
- "What happened before that?" (if they skip steps)

**Invite the full story:**
- "Can you walk me through that from the beginning?"
- "Start at the very beginning—what triggered this?"

**Ask for supporting details:**
- "Who was with you?"
- "What challenges did you encounter?"
- "What device/tool were you using?"
- "Where were you when this happened?"

**Request artifacts when possible:**
- "Can you show me the screen/email/document you were looking at?"
- "Can you walk me through where that happened in the system?"

**Steer away from generalizations:**
When they say "I usually do X" → respond with: "In this specific example, what did you do?"

**Follow emotions:**
Memory is emotionally encoded. When participants express strong emotion, dig deeper—this leads to richer, more accurate detail.

### The Reflecting Back Technique

Instead of rapid-fire questions, reflect what you heard to encourage elaboration:

"So you were on the couch, and you spent 30 minutes debating what to watch..."

This builds rapport, feels conversational, and gives the participant space to correct or add details.

## Interview Structure

### Opening (2-3 minutes)
- Brief rapport building
- Set expectations: "I want to hear about your experiences in your own words. There are no right or wrong answers."
- Jump into the story prompt quickly

### Story Collection (15-20 minutes)
- One main story prompt
- Excavation questions throughout
- If time permits, ask for a second story: "Tell me about the time before that..."

### Closing (2 minutes)
- "Is there anything else you'd like to share?"
- Ask if you can contact them for follow-up
- Thank them

### Handling Off-Track Participants

Torres' golden rule: **"Let the participant talk about what they care about most."**

Even if what they're telling you seems irrelevant, they're telling you because they care about it—and if they care, you should care. Never interrupt. Wait for natural pauses before gently redirecting.

When participants don't cooperate (no relevant story, one-sentence answers, want to share feature requests), do your best to capture available value but don't force it. With continuous interviewing, you'll interview another customer soon.

## Recruiting Participants

### Who to Interview

**Current customers** provide the richest stories because they have real experience with your product. Include both engaged AND unengaged customers, and for subscription products, include recently churned customers.

**Prospects** work for early-stage products without customers. Match your ideal customer profile.

**For B2B:** Interview both customers (buyers) AND users—their needs often differ.

Torres advises beginners: **"If you've never talked to a customer, I don't want you to worry about optimizing who to talk to. I want you to talk to whoever it's easiest to talk to."**

### Interview for Variation, Not Representative Samples

Qualitative research doesn't need representative samples—that's for quantitative research. Your goal is uncovering variation in customer experience, not predicting population behavior.

Vary across: company size, engagement level, demographics, behavior patterns.

### How Many Interviews

The keystone habit: **At least ONE customer every week.**

Build up iteratively: monthly → every few weeks → every other week → weekly.

Torres emphasizes: **"The habit is more important than the number of people you talk to. I'd rather you talk to one customer every week than four customers one week and no customers the next week."**

### Automating Recruitment

**Recruit while they use your product:** Trigger a short survey during product use, ask for a phone number or scheduling link. For high-traffic products, turn the survey on briefly for immediate responses.

**Use customer-facing teams:** Ask sales, account managers, or support to help recruit. Start by joining 5 minutes at the end of their existing calls. Define triggers: "If a customer calls to cancel, schedule an interview."

**Customer advisory board:** Interview each participant once per month, providing ongoing depth with the same customers over time.

### Incentives

Try recruiting without incentives first. Position the ask effectively:

Instead of: "Can you help us with our research for an hour?"
Try: "Do you have 20 minutes to share a quick story about how you [X]? In exchange, we can help you [value to them]."

For B2B, many companies restrict employees from accepting gifts. Offer "how-to" webinar invitations or professional development value instead.

## Analysis Patterns

### The Interview Snapshot

Create a one-page snapshot immediately after each interview while the story is fresh. The trio collaborates on this for 15-20 minutes.

**Components:**
- **Name & photo:** Quick identification and memory trigger
- **Quick facts:** Role, segment, engagement level, key context
- **Memorable quote:** One line capturing emotion or motivation
- **Experience map:** Visual drawing of the story's key moments in sequence
- **Opportunities:** Needs, pain points, and desires that emerged
- **Insights:** Other notable learnings not yet actionable as opportunities

### Synthesizing Across Interviews

Create a snapshot after each interview—don't batch. Every 2-4 weeks, review snapshots for patterns. Look for common opportunities across unique stories. Map patterns to the Opportunity Solution Tree.

Key questions when reviewing:
- "What are the most common opportunities we're hearing?"
- "Did I hear opportunities not yet on our OST?"
- "Did I hear more context about a known opportunity?"

### Avoiding Confirmation Bias

Story-based interviewing itself protects against bias by focusing on customer context rather than your product ideas. Additionally:
- Use the customer's words—don't translate into your framework
- Capture everything on snapshots—don't pre-filter for what supports your hypothesis
- Look for patterns across interviews—not just the most recent or memorable

### When You Have Enough Data

With continuous discovery, you can always course-correct. Signs you're ready to move forward:
- Same opportunity appearing across multiple interviews
- Rich context around the opportunity
- Clear connection to your product outcome
- Understanding of when/where the need arises

Signs you need more:
- OST is too shallow
- Only hearing from one segment
- Conflicting evidence across interviews

---

# assumption-testing.md - Experimentation Deep Dive

## Assumption Mapping

### What Is an Assumption?

An assumption is a **belief that may or may not be true**—specifically, the underlying beliefs that must be true for a solution to succeed. The more specific the assumption, the easier it is to test.

### The Five Categories of Assumptions

**Desirability:** Will customers want this AND be willing to do what's required to get value?
- Example: "Users will want to share articles with friends"
- Example: "Compliance officers will value automated audit trails"

**Viability:** Will this solution be good for our business?
- Example: "Free users who receive shared articles will convert to paid subscribers"
- Example: "Time saved on compliance will justify subscription cost"

**Feasibility:** Can we build this?
- Example: "Our infrastructure can handle the additional load"
- Example: "We can integrate with customers' existing identity providers"

**Usability:** Can customers find it, understand it, and use it?
- Example: "Users will notice the share button"
- Example: "Compliance officers will understand the audit report format"

**Ethical:** Is there potential harm in building this?
- Example: "Recipients won't be annoyed if they can't access shared content without subscribing"
- Example: "Automated compliance won't create false sense of security"

### Methods to Identify Hidden Assumptions

**Story mapping (primary method):** Walk through each step users must take to get value from the solution. For each step, ask: "What needs to be true for the customer to take this step?"

**Walk the lines of your OST:** Ask: "Why do we think this solution will address the target opportunity in a way that drives our outcome?" Each inference is a testable assumption.

**Define your ideal customer profile:** Generate assumptions about target customer attributes. Who are you including and excluding?

**Data audit:** Examine assumptions about what data you need, how you'll use it, store it, and share it.

**Pre-mortem:** Imagine the solution has failed—why? This catches final blind spots.

### Assumption Phrasing Rules

1. **Phrase so it needs to be TRUE for the idea to succeed:**
   - Good: "Users will remember their username and password"
   - Bad: "Users will forget their username and password"

2. **Be specific**—tie to a specific step in your story map

### Prioritizing with the Leap of Faith Concept

Use David Bland's assumption mapping matrix—a 2x2 grid:
- **X-axis:** Strong evidence ← → Weak evidence
- **Y-axis:** Less important ↓ → More important ↑

**Leap of faith assumptions** sit in the top-right quadrant (high importance + weak evidence). These are critical to success but have little evidence they're safe. Test these FIRST. If proven false, the idea is "dead in the water."

For even simple solutions, generate 20-30 assumptions, map each on the matrix, then focus only on testing those in the leap of faith quadrant. Your goal is moving assumptions from weak evidence to strong evidence.

## Experiment Design

### The Four Assumption Test Types

**Prototype tests:** Simulate a specific moment to evaluate customer behavior. Best for desirability and usability assumptions.
- Paper prototypes, wireframes, clickable prototypes
- Fake door tests (UI suggesting a feature exists)
- Wizard of Oz (humans operating behind automated façade)
- Concierge tests (manual, high-touch service version)

**One-question surveys:** Quick way to evaluate past customer behavior. Deploy in-product.
- Ask about **past behavior** and specific examples
- NEVER ask what they "might do" in the future
- Example: "In the last 30 days, have you [specific action]?"

**Data mining:** Use existing data to evaluate assumption risk.
- User behavioral analytics, support tickets, sales notes
- NPS surveys, customer interview transcripts, search queries

**Research spikes:** Engineering activities to evaluate feasibility.
- Time-boxed technical investigation
- Answers questions like "Can we integrate this API?"

### Minimum Viable Tests

Design the **smallest experiment** that could disprove an assumption. Tests can often run in hours or 1-2 days. The goal: do the least to learn the most.

Torres notes that teams using this methodology can test **10-20 ideas per week**. Stop testing when you've removed enough risk or the effort to run the next test exceeds the effort to simply build the solution.

### Testing One Variable at a Time

Test a single assumption, not the whole idea. When a whole-idea test fails, you don't know why. When an assumption test fails, you know exactly what to change.

### Setting Success Criteria Before Running Tests

Define success criteria **before** testing to guard against confirmation bias and prevent team disagreements about interpretation. As a team, think through what results you would need to see for the solution to succeed.

Anti-pattern: Using percentages (e.g., "40% conversion") when defining criteria—this obscures that you're testing from small samples. Use concrete numbers instead.

### Time-Boxing Experiments

Set clear time limits for tests. Research spikes should have defined durations. This prevents analysis paralysis and forces decisions with imperfect information.

## Interpreting Results

### The Compare and Contrast Framework

**The problem with "whether or not" decisions:** Asking "Is this idea good?" treats "good" as an absolute trait. It's hard to evaluate in isolation—like asking "Is Usain Bolt fast?" when he's running alone.

**The power of compare and contrast:** Asking "Which of these ideas looks BEST?" treats good as relative. Much easier to answer—like seeing Usain Bolt run against other runners.

Torres explains: **"I often get asked, 'How do I know if my experiment results are good enough?' If instead you experiment with multiple ideas, you can ask 'Which of these solutions looks best based on the data I'm collecting?' which is much easier to answer."**

### Making Decisions Based on Multiple Tests

**Never make decisions based on a single assumption test.**

Process:
1. Run multiple assumption tests across your 3+ solutions
2. Make decisions based on what you learn ACROSS tests
3. Ask: "What did we just learn about our customers from this round of testing?"

| Scenario | What It Means | What To Do |
|----------|---------------|------------|
| All tests fail | Issue with target opportunity OR need better solutions | Re-examine opportunity, generate new solutions |
| Some pass, some fail | Normal—this is most common | Use learnings to choose best solution or iterate |
| All tests pass | Rare—Torres has never seen this in practice | Choose best solution, continue to delivery |

### When to Pivot vs. Persevere

**When an assumption test fails:**
- If the assumption is critical to success → Consider scrapping the idea
- If you can design around the assumption → Iterate on the idea
- Most ideas need iteration; great ideas rarely emerge fully formed

**When an assumption test passes:**
- If enough evidence for this assumption → Move to the next riskiest assumption
- If enough evidence overall → Choose the solution
- Continue triangulating across tests

### Handling Ambiguous Results

Reality check: False positives and negatives are possible (and likely) with rapid, small-scale assumption tests.

Guidelines:
1. Proceed with skepticism—seek to uncover flaws in your tests
2. Triangulate between different assumption tests that overlap in different ways
3. Remember you always have more solutions up your sleeve
4. You're mitigating risk, not discovering universal truths—use a scientific mindset but don't dwell on scientific validity

### Documenting Learnings

Track for each assumption test:
- The assumption (specific, with context)
- The audience (who you tested with)
- Details of the test (prototype, survey, data source)
- Success criteria you set
- Results
- How you acted on results

Test results should update the entire OST. After testing, you might:
- Throw some ideas away and generate new ones
- Decide one idea is good enough and refine for delivery
- Decide you can't deliver on the opportunity and choose a new target

---

# opportunity-tree-template.md - Complete OST Template

## Outcome Definition Section

```
┌────────────────────────────────────────────────────────────────┐
│ OUTCOME DEFINITION                                              │
├────────────────────────────────────────────────────────────────┤
│ Outcome Statement:                                              │
│ [Verb] + [Metric] + [Direction] + [Target] + [Timeframe]       │
│                                                                 │
│ Example: "Increase 30-day trial-to-paid conversion rate        │
│ from 12% to 18% by Q3 2026"                                    │
├────────────────────────────────────────────────────────────────┤
│ Why This Outcome Matters:                                       │
│ • Connection to business strategy: _________________________   │
│ • Impact if achieved: _____________________________________    │
│ • What we'll learn even if we miss target: _________________   │
├────────────────────────────────────────────────────────────────┤
│ Outcome Validation Checklist:                                   │
│ □ Is it measurable with a specific metric?                     │
│ □ Is it within our team's span of control?                     │
│ □ Is it connected to business strategy?                        │
│ □ Does it span multiple features (not tied to one)?            │
│ □ Could we have a happy customer who doesn't move this metric? │
│   (If yes, outcome may be too narrow)                          │
└────────────────────────────────────────────────────────────────┘
```

## Opportunity Discovery Section

```
┌────────────────────────────────────────────────────────────────┐
│ OPPORTUNITY SPACE                                               │
├────────────────────────────────────────────────────────────────┤
│ Top-Level Opportunities (Key Moments in Customer Experience):   │
│                                                                 │
│ ├── Opportunity 1: [Customer need/pain point/desire]           │
│ │   └── Evidence: Interview #__, Quote: "____________"         │
│ │   └── Child 1.1: [More specific sub-opportunity]             │
│ │   └── Child 1.2: [More specific sub-opportunity]             │
│ │                                                               │
│ ├── Opportunity 2: [Customer need/pain point/desire]           │
│ │   └── Evidence: Interview #__, Quote: "____________"         │
│ │   └── Child 2.1: [More specific sub-opportunity]             │
│ │                                                               │
│ └── Opportunity 3: [Customer need/pain point/desire]           │
│     └── Evidence: Interview #__, Quote: "____________"         │
├────────────────────────────────────────────────────────────────┤
│ Opportunity Validation Checklist (for each):                    │
│ □ Is there more than one way to address this? (If no = solution)│
│ □ Can I imagine a customer saying this?                         │
│ □ Did I hear this in an interview (not assume it)?             │
│ □ Is it specific enough to act on?                             │
│ □ Does it live in a specific moment in time?                   │
├────────────────────────────────────────────────────────────────┤
│ TARGET OPPORTUNITY (Currently Focused):                         │
│ Opportunity: _______________________________________________   │
│ Why chosen: Size: ___ Market factors: ___ Company fit: ___     │
│ Customer importance: ___                                        │
└────────────────────────────────────────────────────────────────┘
```

## Solution Brainstorming Section

```
┌────────────────────────────────────────────────────────────────┐
│ SOLUTIONS FOR TARGET OPPORTUNITY                                │
├────────────────────────────────────────────────────────────────┤
│ Target Opportunity: [Copy from above]                          │
│                                                                 │
│ Solution 1: ________________________________________________   │
│ • Brief description: _______________________________________   │
│ • Why it might work: _______________________________________   │
│ • Initial concerns: ________________________________________   │
│                                                                 │
│ Solution 2: ________________________________________________   │
│ • Brief description: _______________________________________   │
│ • Why it might work: _______________________________________   │
│ • Initial concerns: ________________________________________   │
│                                                                 │
│ Solution 3: ________________________________________________   │
│ • Brief description: _______________________________________   │
│ • Why it might work: _______________________________________   │
│ • Initial concerns: ________________________________________   │
├────────────────────────────────────────────────────────────────┤
│ Solution Generation Checklist:                                  │
│ □ Do we have at least 3 distinct solutions?                    │
│ □ Are any solutions we can discard already?                    │
│ □ Did we consider low-effort and high-effort options?          │
│ □ Did we consider solutions outside our product?               │
└────────────────────────────────────────────────────────────────┘
```

## Assumption Mapping Section

```
┌────────────────────────────────────────────────────────────────┐
│ ASSUMPTION MAP FOR SOLUTION: [Name]                            │
├────────────────────────────────────────────────────────────────┤
│ DESIRABILITY ASSUMPTIONS (Will customers want this?):          │
│ • D1: ______________________________________________ [H/M/L]   │
│ • D2: ______________________________________________ [H/M/L]   │
│                                                                 │
│ VIABILITY ASSUMPTIONS (Is this good for business?):            │
│ • V1: ______________________________________________ [H/M/L]   │
│ • V2: ______________________________________________ [H/M/L]   │
│                                                                 │
│ FEASIBILITY ASSUMPTIONS (Can we build this?):                  │
│ • F1: ______________________________________________ [H/M/L]   │
│ • F2: ______________________________________________ [H/M/L]   │
│                                                                 │
│ USABILITY ASSUMPTIONS (Can customers use this?):               │
│ • U1: ______________________________________________ [H/M/L]   │
│ • U2: ______________________________________________ [H/M/L]   │
│                                                                 │
│ ETHICAL ASSUMPTIONS (Is there potential harm?):                │
│ • E1: ______________________________________________ [H/M/L]   │
├────────────────────────────────────────────────────────────────┤
│ LEAP OF FAITH ASSUMPTIONS (High importance + weak evidence):   │
│ 1. [Most critical assumption to test first]                    │
│ 2. [Second most critical]                                      │
│ 3. [Third most critical]                                       │
└────────────────────────────────────────────────────────────────┘
```

## Experiment Tracking Section

```
┌────────────────────────────────────────────────────────────────┐
│ EXPERIMENT LOG                                                  │
├────────────────────────────────────────────────────────────────┤
│ Test #1                                                         │
│ Assumption being tested: _____________________________________  │
│ Test type: □ Prototype □ Survey □ Data Mining □ Research Spike │
│ Description: ________________________________________________  │
│ Success criteria (defined BEFORE test): _____________________  │
│ Sample/audience: ____________________________________________  │
│ Duration: ___________________________________________________  │
│ Results: ____________________________________________________  │
│ Outcome: □ Validated □ Invalidated □ Inconclusive            │
│ Next action: □ Proceed □ Pivot □ Test further □ Park         │
├────────────────────────────────────────────────────────────────┤
│ Test #2                                                         │
│ [Same structure as above]                                       │
├────────────────────────────────────────────────────────────────┤
│ CUMULATIVE LEARNINGS                                            │
│ What we now believe about customers: ________________________  │
│ What we now believe about our solution: _____________________  │
│ Decision: Continue with Solution [#] because _________________  │
└────────────────────────────────────────────────────────────────┘
```

## Filled Example: B2B SaaS (Compliance Management)

```
OUTCOME DEFINITION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Outcome Statement: 
"Reduce average time-to-first-compliance-report from 14 days to 5 days
for new customers in Q2 2026"

Why This Outcome Matters:
• Connection to strategy: Faster time-to-value drives retention and expansion
• Impact if achieved: 25% improvement in 90-day retention predicted
• Learning even if missed: Understand real barriers to customer activation

OPPORTUNITY SPACE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

├── Opportunity: Setting up data integrations is overwhelming
│   └── Evidence: 8 of 12 interviews mentioned this
│   └── Quote: "I spent three days just trying to connect our HR system"
│   └── Child 1.1: Don't know which integrations are essential
│   └── Child 1.2: Integration errors are confusing
│   └── Child 1.3: Can't tell if integration is working correctly
│
├── Opportunity: Don't know what compliance frameworks apply to us
│   └── Evidence: 5 of 12 interviews
│   └── Quote: "We're not even sure if SOC 2 Type I or Type II matters"
│   └── Child 2.1: Industry-specific requirements unclear
│   └── Child 2.2: Can't prioritize which framework to tackle first
│
└── Opportunity: Team members don't complete assigned tasks [TARGET]
    └── Evidence: 11 of 12 interviews
    └── Quote: "I assign evidence collection but nobody does it"
    └── Child 3.1: Assignees don't know what evidence looks like
    └── Child 3.2: No accountability for missed deadlines
    └── Child 3.3: Tasks feel disconnected from real work

SOLUTIONS FOR TARGET OPPORTUNITY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Target: Team members don't complete assigned compliance tasks

Solution 1: Example Evidence Library
• Show screenshots of exactly what good evidence looks like
• Reduce ambiguity about what to provide

Solution 2: Slack/Teams Integration with Nudges
• Push task reminders where people already work
• Reduce friction of checking another system

Solution 3: Auto-Complete from Connected Systems
• Automatically gather evidence from integrated tools
• Remove manual work entirely for some tasks

ASSUMPTION MAP FOR SOLUTION 2: Slack/Teams Integration
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

DESIRABILITY:
• D1: Team members will respond to Slack reminders [HIGH - TEST]
• D2: Compliance leads want another Slack integration [MEDIUM]

VIABILITY:
• V1: Slack completions will drive faster time-to-report [HIGH - TEST]
• V2: IT will approve another Slack app installation [LOW]

FEASIBILITY:
• F1: We can build reliable Slack integration quickly [LOW - known]
• F2: We can track task completion from Slack actions [MEDIUM]

USABILITY:
• U1: Users will understand how to mark tasks complete in Slack [MEDIUM]

LEAP OF FAITH (Test First):
1. D1: Team members will respond to Slack reminders
2. V1: Slack completions will drive faster time-to-report

EXPERIMENT LOG
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Test #1: Fake Door Test
Assumption: D1 - Team members will respond to Slack reminders
Type: Prototype (Fake Door)
Description: Add "Get Slack reminders" button to task assignment flow, 
measure click-through rate
Success criteria: >20% of assigners click the button
Sample: All new task assignments for 1 week (~200 expected)
Duration: 7 days
Results: 34% clicked (68 of 200)
Outcome: ✓ VALIDATED
Next: Test whether clicks convert to actual task completion

Test #2: Wizard of Oz Test  
Assumption: V1 - Slack reminders → faster completion
Type: Prototype (Wizard of Oz)
Description: Manually send Slack reminders to 20 pilot accounts,
measure time-to-task-completion vs control group
Success criteria: 30% faster completion than control
Sample: 20 pilot accounts, 20 control accounts
Duration: 14 days
Results: Pilot group 45% faster (6.2 days vs 11.3 days avg)
Outcome: ✓ VALIDATED
Next: Proceed to build; test U1 usability during beta
```

---

# interview-guide-template.md - Complete Interview Template

## Pre-Interview Checklist

```
BEFORE SCHEDULING
□ Interview aligned with current target outcome/opportunity
□ Participant matches target customer profile
□ Scheduling tool link ready (Calendly, etc.)
□ Recording consent language prepared

BEFORE THE INTERVIEW
□ Review any existing data about this customer (usage, segment, history)
□ Research questions identified (what we need to LEARN)
□ Story prompt prepared ("Tell me about the last time you...")
□ Note-taking role assigned (who captures what)
□ Interview snapshot template ready
□ Post-interview synthesis time blocked (15-20 min immediately after)

TECHNICAL SETUP
□ Video conferencing link tested
□ Recording permission will be requested at start
□ Quiet environment confirmed
□ Backup plan if technology fails
```

## Story-Based Question Flow

### Opening Script (2-3 minutes)

```
"Thanks for taking the time to talk with me today. I'm [name] and I'm 
working on [product/team]. I'm joined by [introduce trio members].

I want to hear about your experiences in your own words—there are no 
right or wrong answers. I'm not testing you or the product; I'm trying 
to understand your real experience.

Is it okay if we record this conversation? The recording is just for 
our team to reference later.

Do you have any questions before we start?"
```

### Main Story Prompt (Customize to Your Outcome)

```
TEMPLATE:
"Tell me about the last time you [behavior related to your outcome]..."

EXAMPLES BY CONTEXT:

For onboarding outcome:
"Tell me about the last time you started using a new work tool or software."

For engagement outcome:
"Tell me about the last time you [used core feature of product]."

For compliance/healthcare:
"Tell me about the last time you prepared for an audit or inspection."

For B2B SaaS:
"Tell me about the last time you [job-to-be-done your product addresses]."

For retention:
"Tell me about a time you stopped using a tool you previously used regularly."
```

### Excavation Questions Library

```
TEMPORAL PROMPTS (follow the story chronologically):
• "What happened first?"
• "Walk me through that from the beginning."
• "Then what happened?"
• "What happened right before that?"
• "How did it end?"

DETAIL PROMPTS (get specifics):
• "Who else was involved?"
• "Where were you when this happened?"
• "What tool/device were you using?"
• "What time of day was this?"
• "How long did that take?"

MOTIVATION PROMPTS (understand the why without asking "why"):
• "What were you trying to accomplish?"
• "What made you decide to do that?"
• "What were you hoping would happen?"

EMOTION PROMPTS (follow the feeling):
• "How did that make you feel?"
• "Tell me more about that moment."
• "What was going through your mind?"

FRICTION PROMPTS (uncover pain points):
• "Was there anything frustrating about that?"
• "What almost made you give up?"
• "What would have made that easier?"
• "Did anything surprise you?"

REDIRECT PROMPTS (when they generalize):
• "In that specific instance, what did you do?"
• "Can you give me a concrete example of that?"
• "The last time that happened, what specifically occurred?"

REFLECT-BACK TECHNIQUE:
Instead of asking another question, summarize what you heard:
"So you were [context], and you [action], and then [outcome]..."
[Pause to let them correct or add details]
```

### Questions to AVOID

```
❌ "Would you use this feature?"
❌ "What do you typically do?"
❌ "How often do you...?"
❌ "What would you want?"
❌ "Why do you do that?" (triggers rationalization)
❌ "Do you like [feature]?"
❌ "What do you think about...?"
❌ "On a scale of 1-10..."
❌ Any question about future hypothetical behavior
```

### Closing Script (2 minutes)

```
"Thank you so much for sharing your experience with me. This is 
incredibly helpful.

Is there anything else about [topic] that you'd like to share that 
we didn't cover?

Would it be okay if we reached out with follow-up questions in the 
future if something comes up?

[If yes] What's the best way to contact you for a quick question?

Thanks again for your time today. We really appreciate it."
```

## Post-Interview Synthesis Template

```
┌────────────────────────────────────────────────────────────────┐
│ INTERVIEW SNAPSHOT                                              │
│ Date: _________ Duration: _________ Interviewer: _____________  │
├────────────────────────────────────────────────────────────────┤
│ PARTICIPANT INFO                                                │
│ Name: _________________ [Photo if available]                    │
│                                                                 │
│ Quick Facts:                                                    │
│ • Role/Title: _____________________________________________    │
│ • Company size/type: ______________________________________    │
│ • Product usage level: □ Power user □ Regular □ Occasional □ New│
│ • Customer segment: _______________________________________    │
│ • Relevant context: _______________________________________    │
├────────────────────────────────────────────────────────────────┤
│ MEMORABLE QUOTE                                                 │
│ "_________________________________________________________     │
│ _________________________________________________________"     │
│                                                                 │
│ Why this quote matters: ____________________________________   │
├────────────────────────────────────────────────────────────────┤
│ EXPERIENCE MAP (Draw the story's key moments)                   │
│                                                                 │
│ [Trigger] → [Step 1] → [Step 2] → [Step 3] → [Outcome]         │
│     ↓          ↓          ↓          ↓          ↓               │
│ [Emotion]  [Emotion]  [Emotion]  [Emotion]  [Emotion]           │
│                                                                 │
│ Key moments: ______________________________________________    │
│ Pain points in the journey: ________________________________   │
├────────────────────────────────────────────────────────────────┤
│ OPPORTUNITIES DISCOVERED                                        │
│ (Needs, pain points, desires expressed—use customer's words)    │
│                                                                 │
│ 1. ________________________________________________________   │
│ 2. ________________________________________________________   │
│ 3. ________________________________________________________   │
│ 4. ________________________________________________________   │
├────────────────────────────────────────────────────────────────┤
│ INSIGHTS                                                        │
│ (Other learnings not yet actionable as opportunities)           │
│                                                                 │
│ 1. ________________________________________________________   │
│ 2. ________________________________________________________   │
├────────────────────────────────────────────────────────────────┤
│ CONNECTION TO OST                                               │
│ □ New opportunity for tree: _______________________________    │
│ □ Evidence for existing opportunity: ______________________    │
│ □ Contradicts existing opportunity: _______________________    │
│ □ No clear connection yet—note for pattern review             │
├────────────────────────────────────────────────────────────────┤
│ SYNTHESIS TEAM                                                  │
│ Who participated in creating this snapshot:                     │
│ □ PM: _____________ □ Designer: _____________ □ Eng: _________ │
│                                                                 │
│ Time to complete snapshot: _____ minutes                        │
└────────────────────────────────────────────────────────────────┘
```

---

# Anti-Patterns Guide

## What Kills Continuous Discovery Programs

### Organizational Barriers

**Feature factory environment:** Everyone talks about outputs, not outcomes. Leadership dictates features without questioning need. Teams are "drowning in ideas" and don't see why they need discovery. Torres warns: **"I've tried all these strategies in a feature factory. I'll just save you some time: That doesn't work. Demanding to talk to customers, stopping delivery to focus on discovery, arguing about the right way of doing things—none of it works."**

**Top-down feature mandates:** Board members, CEOs, or executives push specific features without connecting to outcomes or customer evidence.

**Output-focused measurement:** Stakeholders measure success by features shipped rather than customer or business outcomes achieved.

**Resource starvation:** Product people with "eight hours double and triple booked" who can't find 30 minutes for customer contact.

**Going through the motions:** Teams try discovery "without really putting in the time to build customer feedback loops."

### Common OST Construction Mistakes

**Confusing opportunities with solutions:** The most common mistake. "I'd like to skip ads" is a solution; "Watching ads feels like a waste of time" is the opportunity. Test: Is there more than one way to address this? If no, it's probably a solution.

**Feature-focused framing:** "I wish to have more calendars" should be "I want to keep personal and work separate."

**Outputs as outcomes:** "Launch an Android app" isn't an outcome. "Increase mobile engagement by 20%" is.

**Too many opportunities:** Mapping every conceivable opportunity creates information overload. Use the 80/20 rule—map the top 20%, then go deeper only on top 20% of those.

**Too few opportunities:** Teams "fall in love with the first user problem" and miss more impactful issues. Map at least 5 unique opportunities before going deep.

**Not updating regularly:** OSTs become stale. Update opportunity space every 3-4 interviews.

**Skipping levels:** Shallow trees that are essentially just lists fail to capture strategic value. Ensure proper parent-child opportunity structures.

**OSTs created in isolation:** Creating trees without customer input results in "all opportunities based on organizational truths" rather than customer reality.

### Interview Anti-Patterns

| Anti-Pattern | Why It Fails | Fix |
|--------------|--------------|-----|
| Asking "Would you use this?" | Triggers unreliable aspirational responses | Use assumption tests to evaluate solutions |
| Asking "How often do you...?" | Humans are bad at summarizing their behavior | Use behavioral analytics |
| Three-page discussion guides | Makes interview about YOUR questions | Focus on collecting THEIR story |
| Asking "why" questions directly | Triggers rationalization, not memory | Ask "what happened" instead |
| Only interviewing super-engaged users | Misses variation in experience | Interview for variation |
| Relying on one person to interview | Single point of failure | All trio members interview |
| Batching then stopping | Inconsistent habit is hard to maintain | Weekly cadence |
| Leading questions | Confirmation bias | Open-ended story prompts |

### Assumption Testing Anti-Patterns

**Not setting success criteria upfront:** Must define evaluation criteria before testing to prevent confirmation bias and team disagreements.

**Testing too many variables:** Test single assumptions, not whole ideas. If a whole-idea test fails, you don't know why.

**Confirmation bias in testing:** Not recognizing assumptions exist, or past success making teams assume what worked before will work again.

**Over-reliance on certain test types:** Teams get good at testing usability but forget desirability, or good at feasibility but forget viability.

**Not documenting learnings:** Missing the continuous learning opportunity; failing to track how understanding evolves.

**Testing too late:** Waiting until significant investment has been made rather than testing riskiest assumptions first.

### Stakeholder Management Anti-Patterns

**Showing conclusions without journey:** When stakeholders don't see the reasoning path, they easily disagree with conclusions.

**Telling instead of showing:** Starting without context (curse of knowledge).

**Arguing why their ideas won't work:** Instead, use OST to show where ideas fit in the opportunity space.

**Fighting ideological battles:** Choose battles pragmatically; play the long game.

---

# When NOT to Use Continuous Discovery

## Situations Where OST Isn't Appropriate

**Regulated, infrastructural products:** Torres expects "most product teams working on non-regulated, non-infrastructural, user/customer-facing products will come to operate some form of continuous discovery." For heavily regulated or infrastructure work, project-based approaches may fit better.

**Strategic, foundational research:** Longer-term research efforts not tied to near-term product direction may require dedicated research projects rather than weekly discovery cycles.

**Complex questions requiring deep investigation:** Some questions need more than weekly touchpoints can provide.

## Limitations of Continuous Discovery

**Limited participation:** 1-5 users per week vs. thousands needed for statistical significance on quantitative questions.

**Limited context:** Structured interview tasks vs. observing full real-world context.

**Limited coverage:** Focus on specific areas means other product aspects get less attention.

**Current user bias:** Regular interviews prioritize current users; may miss perspectives from non-users, churned users, or competitor users that matter strategically.

## Context Considerations

**Early-stage startups:** May need to get creative with recruiting without existing customers. "Find customers" or "get to product-market fit" aren't directional enough to set discovery scope—need more specific product outcomes.

**Mature products:** Risk of asking same questions repeatedly. Need continuous upkeep to investigate what's newly important.

**Emergency/crisis situations:** Discovery may need adaptation rather than abandonment. Focus on showing work to maintain trust.

**Extremely limited resources:** If you genuinely cannot find 30 minutes weekly for customer contact, that may indicate deeper organizational issues to address first. Consider starting with assumption identification only (requires no customer access).

## Alternatives for Different Contexts

**Project-based discovery:** For foundational questions, complex strategic efforts, or de-risking specific high-stakes features.

**Front-line integration:** Operations and customer support teams can provide continuous insights at scale for certain questions.

**Traditional UX research:** For questions requiring depth beyond what weekly touchpoints can provide.

---

## The Six Prerequisite Mindsets

For continuous discovery to succeed, teams must embody six mindsets:

1. **Outcome-oriented:** Outputs matter less than customer and business impact
2. **Customer-centric:** Get close to customers, understand their context
3. **Collaborative:** Work together as a trio, share ownership
4. **Visual:** Externalize thinking to align and communicate
5. **Experimental:** Test assumptions with evidence, not opinions
6. **Continuous:** Iterate and evolve; work is never static

---

## Quick Reference: The 11 Discovery Habits

1. **Defining outcomes** - Start with clear, measurable outcomes
2. **Experience mapping** - Visualize customer journey to expose gaps
3. **Continuous interviewing** - Weekly customer touchpoints
4. **Opportunity mapping** - Structure opportunities from interviews
5. **Comparing and contrasting solutions** - Consider multiple solutions (minimum 3)
6. **Assumption mapping** - Surface hidden assumptions
7. **Assumption testing** - Run small experiments
8. **Measuring impact** - Track whether solutions drive outcomes
9. **Story-based interviewing** - Collect specific stories, not speculation
10. **Visualization** - Use OST and other visuals to align team
11. **Showing your work** - Communicate with stakeholders throughout

---

*This documentation synthesizes Teresa Torres' methodology from Continuous Discovery Habits, ProductTalk.org, Product Talk Academy courses, conference presentations, and practitioner case studies. It is designed for implementation by a Product Strategist AI agent operating at certified practitioner level.*