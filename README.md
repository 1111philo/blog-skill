# 1111 Blog Skill

These are the instructions Claude follows when it helps me write and publish the [1111 Blog](https://philosophers.group). I'm sharing them so you can see how the blog gets made, and so you can take them, use them and make them better.

A skill is a set of instructions that an AI follows. This one is plain text. **Start with [SKILL.md](SKILL.md).** You don't need to code to read it.

## What it does

- Works like an editor. It starts from my words, asks questions, checks facts and says when a draft sounds too much like AI.
- Never invents stories, opinions, feelings, quotes or numbers for me.
- Never publishes. It saves drafts, and I press the button.
- Checks every post against nonprofit rules: no politics and no private gain.
- Makes featured images and fills in the WordPress settings.

## Make it your own

It's written for my blog, so change these parts of SKILL.md first:

1. The name and description at the top
2. The links to this repository and to philosophers.group
3. Section 4, voice, and section 7, readers
4. Section 8, categories and colors

Then zip the folder and add it to Claude as a skill. To send drafts, Claude also needs your WordPress.com account connected. The image script needs Python with `pillow`, `numpy` and `opencv-python-headless`.

## Suggest a change

[Open an issue](https://github.com/1111philo/blog-skill/issues) and tell me what's missing, confusing or wrong. Pull requests are welcome too. I decide what goes in, because Claude follows whatever is here.

## License

[MIT](LICENSE), copyright 2026 11:11 Philosopher's Group. The fonts in `assets` have their own Open Source licenses, stored next to them.

Blake Bertuccelli-Booth
