# Recruiter replies and interview prep

## Replying to a recruiter

Draft, never send: the user sends every message themselves. Keep it under 120 words, answer exactly what was asked, propose two or three concrete time slots in the recruiter's time zone (and the user's in brackets), and repeat nothing that contradicts the application's `answers.md`. If the recruiter asks for salary and the form already had a number, use that number or band, not a new one.

Before drafting, check the message for scam signals (see SKILL.md): a mismatched email domain, a request to move to a chat app, a payment or equipment request, an "offer" without an interview. Flag those instead of drafting a warm reply.

## The prep sheet

Every call gets `prep.md` in that application's folder. Build it from the application's `jd.md`, `answers.md`, `fit.md` and `profile/facts.md`, plus a little research on the company (its careers page, recent posts, the interviewer's public role if named). Cite every outside source with its URL and the date checked.

Write it for a reader who is nervous and has 15 minutes: plain words, short sections, the answers in the user's own voice in quote blocks. Use this structure:

```markdown
# Call prep: <Company> <call type>, <day date>

<time in the user's zone (and the interviewer's)>, <video link location>.
With: <name>, <title>. <Recruiter or engineer, and what that means for depth.>
Role: <title>, <location / remote>. Job post: `jd.md` in this folder.

## Rules for this call
- What this interviewer is checking (for a recruiter screen: story matches the CV, level fits, logistics work, salary in range).
- Anything the company states about the process (for example "no AI tools during interviews": close everything).
- Practical: join 5 minutes early, camera, charger, quiet room.

## Numbers that must match the form
| Question | Answer |
|---|---|
| Years of experience | <exactly what answers.md says> |
| Current role | ... |
| Location / work authorization | ... |
| Expected salary | <the number or band on the form>. Don't go below it on the call |
| Current salary | <the line to use if they decline to disclose> |
| Notice / start date | ... |

## 1. "Tell me about yourself" (60 to 90 seconds)
> <answer in the user's voice: present role, one or two strongest projects for THIS job, why this role now>

## 2. "Why <Company>? Why this role?"
> <two specific reasons tied to the company's own words or product, with sources>

## 3. "Why are you looking to leave?"
> <honest, forward-looking, never negative about the current employer>

## 4. Likely screening questions
For each must-have marked `partial` or `missing` in fit.md, one honest gap answer:
> <what the user has that is closest, said plainly; what they have not done; how they would close the gap>
Note under each: what not to claim, and why the honest answer is safer when the technical round digs in.

## 5. Two short stories (if asked for an example)
Situation, what the user did, what changed. Each built only from facts.md lines.

## 6. Questions to ask them (pick 3)

## 7. Don't say
- Every claim on the user's blocklist that is relevant here, in plain words.
- Anything facts.md marks as private (team changes, NDA names, unverified numbers).
- Any number that is not on the form or in facts.md.

Sources checked <date>: <list>.
```

Two patterns made the biggest difference in practice:

1. **The "numbers that must match" table.** Recruiters compare what is said on the call with what the form says. A salary or years-of-experience mismatch reads as dishonesty even when it is a slip.
2. **Honest gap answers prepared in advance.** A candidate who names a gap calmly and shows the nearest real experience does better than one who claims the skill and gets caught in the next round. Write those answers before the call, not during it.

After the call, ask the user how it went, update the tracker (`interviewing`, next step, date), and add any new question they were asked to `profile/answers.md` if it has a standard answer.
