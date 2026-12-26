# FDE Simulator

## Problem
New FDEs often build what the customer asked for instead of what the customer needs. Discovery is hard to practice: real customers are too risky, and a trainer can't sit in on every practice meeting.

## Users
- Student: practices with an AI customer
- Trainer: sees what the class is missing

## Goal
A student can take one customer problem from first meeting to accepted solution, with realistic pushback and fair feedback at each stage.

## Release 1: Requirements
A student runs a discovery meeting with Dana, who manages customer service at a fictional online furniture store and asks for a chatbot.

- Sign-in for invited students and trainers
- Dana's scenario, with 11 hidden facts
- A timed discovery meeting by text chat
- A requirements document that Dana reviews and signs off
- A coach score that quotes the meeting as evidence
- A trainer view of what the class missed
- Limits on sessions, messages, and cost

Done when Dana signs off and the coach scores the work.

## Roadmap
- After the pilot: move hosting from Render to AWS
- Release 2, Presentation and ROI: executives approve a budget
- Release 3, Architecture: a technical reviewer accepts the design
- Release 4, Working code: Dana accepts the solution. The code review agent may use the Agent SDK.

## Out of scope for release 1
- Everything on the roadmap
- Voice, file uploads, and extra scenarios
- Using scores as official grades

## Success measures
- The coach matches the trainer's scoring on at least 90% of facts
- Dana gives up no hidden facts in the prompt injection tests
- A new student can finish a session without help
- Cost per session stays under a limit set before launch

## Rules
- Fictional customers and data only
- Hidden facts never reach the public repo. A student's browser only receives facts that student has earned, and the coach names the topic of a missed fact, not the fact itself. Trainers can see all facts.
- Feedback describes strengths and where points were lost, without giving instructions
- A person approves every merge