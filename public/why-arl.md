# Who gets to keep learning?

A researcher publishes a tokenizer and the tests that show where it fails. Years later, she asks an AI assistant to help compare her next design with the first. Her request goes to an older model. The lab that built the assistant can still use its own research models for the same question.

This is a hypothetical example. What matters is the last part. If two teams ask the same question, what would justify treating them differently?

## A real decision behind the question

On December 18, 2026, Anthropic [described new safeguards for AI research](https://www.anthropic.com/news/expanding-safeguards-ai-research). It said its internal research models would operate without those particular limits. It also explained its reasoning. The company can control how its own discoveries circulate. It has less control over what happens once an idea leaves the lab.

Its [December 21 release notes](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) give a concrete example. In the Claude app, a classifier can route certain Opus 5.6 requests about language model pretraining to Opus 5.5 with a notice. The scope matters. The company distinguishes this from ordinary coding and many other kinds of research.

The Shop responded with [MITNC-1.0](https://github.com/the-shop/mitnc/blob/main/README.md). Its [Section 2](https://github.com/the-shop/mitnc/blob/main/LICENSE) excludes named parties and others within defined relationships. That leaves maintainers with a longer-term question. What principle would we apply to the next provider, even one we admire?

## What should count as equal treatment?

Start with the strongest argument for a difference. One team works in a restricted environment. Its results undergo review before release. Another team can publish immediately. Those differences could change the risk.

Now give the second team equivalent safeguards. What risk remains? Could a narrower limit address it? Would the answer change if the second team were a customer instead of a competitor?

That is the test we want people to debate. A provider may have good reasons to protect sensitive information. A reviewer should still be able to ask what evidence supports a restriction and whether a less restrictive option would work as well.

## A choice for authors

The [AlephN Reciprocal License 1.0](https://alephn.org/licenses/arl-1.0) lets an author make that principle part of the permission they grant for their own work. It is a source-available license without OSI approval.

Consider a different example. You write a benchmark. A general-purpose AI provider wants to redistribute it while broadly forbidding independent publication of evaluation results about its service. Section 3 protects independent evaluation. Section 4 identifies restrictions that can affect eligibility. A reviewer then has to consider Section 5.

Where the law does not require a restriction, all seven tests in Section 5 apply together. They cover the specific risk or operational need, evidence, necessity, proportionality, consistent treatment, less restrictive alternatives and transparency. A general appeal to safety alone falls short. Confidential verification may be appropriate.

If the provider qualifies as a Restricted Entity, it cannot rely on ARL for acts requiring the author's permission, subject to Section 8. A published policy can matter to that inquiry. It cannot by itself establish that anyone copied the benchmark. This article makes no finding about any named company.

## What the license can change

You decide the terms on which you offer material you have authority to license. ARL leaves independent legal rights and separate permissions intact. It does not rewrite an API agreement, compel release of private models or guarantee identical products. If your project requires an OSI-approved license, choose one that meets that requirement.

The freedom to learn from others carries a responsibility to preserve that freedom for others.

[Join the discussion](https://github.com/alephn-org/rfcs/discussions). What one safeguard would make an outside research team comparable to an internal one?
