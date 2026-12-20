# Post draft: launch (the whole project)

**Platform**: LinkedIn
**Prompt (verbatim):** "ok now make some post that i can post on linkdein start by saying that i always loved tac fps and valorant is one of the most fun game that i enjoy playing with friends and wanted to know the thought process of levle design that goes into it thats why this was made"
**Media** (LinkedIn allows images *or* one video per post, not both):
- Option A, video: `portfolio/case-study/video/08_greenhouse_pov.mp4` (45 s, 720p, 4.8 MB): first-person runs with the stopwatch and minimap. Or `maps/08_greenhouse/renders/showreel.mp4` (24 s) for the fly-over.
- Option B, images (carousel, in this order): 1) `portfolio/case-study/img/hero.webp` (Observatory from above) 2) `img/checks_v1.webp` + `img/checks_v2.webp` (v1 red spawn sightlines vs v2 none) 3) `img/plan_v3.webp` + `img/plan_v4.webp` 4) `img/3d_site_foundry.webp`. LinkedIn may not accept .webp; convert to PNG/JPG first.

**Link**: the case-study page is private. To put it in the post, share it from its page on claude.ai first, or host `portfolio/case-study/` elsewhere.

LinkedIn shows plain text only (no bold, no headings), so the post below uses line breaks and simple bullets. About 2,000 characters; the limit is 3,000, and roughly the first 210 show before "…see more".

---

## Main version

I've always loved tactical FPS games, and Valorant is one of the most fun games I play with my friends. Every match left me with the same question: what thinking goes into a map like that? Why is a choke exactly that wide, why does a site have two ways in, why does a rotation take as long as it does?

So I built a project to find out: 11 original 5v5 attack/defence maps, designed with Claude (AI) and blocked out in Unreal Engine 5.

How it works:
→ I describe a map in plain language
→ Claude turns it into layout code
→ Python tools time every route at run speed and check what each spawn can see
→ One script builds all 11 maps in Unreal, captures them and checks the captures against the plan

The interesting part wasn't the tooling. It was the reviews.

Version 1 passed every number: all 83 routes inside their timing targets, zero errors. Then I reviewed it as a player, and the problems were obvious. On 9 of 11 maps the spawns could see each other. One site was a 0.7 s walk from the defender spawn. Every map was built on the same template.

Each review became a rule in the validator before anything was redesigned:
• No sightline between spawns. Sites at least 4 s from the defenders and 9 s from the attackers.
• Every site needs two attacker entrances at least 10 m apart (15 of 25 sites had only one).
• Height on every site, narrow chokes against open rooms, one-word callouts, and a plant spot every post-plant position can see.

Four versions later, all 25 sites pass. Then I built every map again in 3D, with crates modelled in Blender, and rendered first-person runs from spawn to every site.

What I learned about level design: timings are the skeleton, but how a map feels comes from what you see at each corner.
What I learned about AI: it turns a rule into working code very fast, but it never once asked whether a site had only one way in. That part was my job.

Every layout is original. Valorant inspired the questions, not the geometry. (Not affiliated with Riot Games.)

Full case study with every version, chart and video: [link]

What should I post next: a breakdown of one map, or everything the AI got wrong?

#leveldesign #gamedev #UnrealEngine5 #Valorant #tacticalshooter #greybox #AI

---

## Short version (about 900 characters)

I've always loved tactical FPS games, and Valorant is one of the most fun games I play with my friends. I wanted to understand the level design thinking behind maps like that, so I built this.

11 original 5v5 maps, designed with Claude and blocked out in Unreal Engine 5. Python tools time every route at run speed, check what each spawn can see, and count the ways into every site.

Version 1 passed every number. Then I reviewed it as a player: spawns that could see each other, a site 0.7 s from the defender spawn, and 11 maps on one template. Each problem became a rule, and it took four versions until all 25 sites passed.

The biggest lesson: passing the numbers doesn't make a good map. The AI wrote every check I asked for, but finding what to check was the design work.

All layouts are original. Not affiliated with Riot Games.

Case study: [link]

#leveldesign #gamedev #UnrealEngine5 #Valorant #AI
