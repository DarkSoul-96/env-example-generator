# env-example-generator — a safe .env.example in one command, secrets never copied

[![CI](https://github.com/DarkSoul-96/env-example-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/DarkSoul-96/env-example-generator/actions/workflows/ci.yml)

For anyone who commits a `.env.example` template: this dependency-free Python
CLI reads your real `.env`, keeps its comments and structure, and writes the
same keys with empty values — so no secret can leak into the template.

> **Transparency:** Built with AI assistance under Mohamed's supervision and
> review — not hand-written by him.
> **الشفافية:** اتعمل بمساعدة الذكاء الاصطناعي وتحت إشراف محمد ومراجعته،
> مش مكتوب بإيده.

## Try it | جرّبه

```bash
python3 env_example_generator.py examples/sample.env
```

```text
# Database
DATABASE_URL=
export API_KEY=

# Feature flags
DEBUG=
```

Write straight to a file, or verify an existing template in CI:

```bash
python3 env_example_generator.py .env -o .env.example
python3 env_example_generator.py .env --check .env.example   # exit 1 on drift
python3 env_example_generator.py .env --placeholder changeme
```

## Details | التفاصيل

- **Safe by design:** values are never copied; even malformed lines are
  dropped instead of passed through, duplicate keys appear once, and the
  tool refuses to overwrite its own input file.
- **Structure kept:** comments, blank lines, and `export ` prefixes survive,
  so the template still documents itself.
- **`--check` for CI:** fails when `.env.example` is missing keys from `.env`
  or carries stale ones, naming each key.
- No dependencies; Python 3.9+. Reads stdin with `-` as the input path.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## بالعربية

أداة بايثون صغيرة من غير أي مكتبات خارجية: بتقرأ ملف `.env` الحقيقي
وبتطلّع `.env.example` آمن للنشر — نفس المفاتيح والتعليقات، والقيم فاضية
تمامًا، فمفيش سرّ يقدر يتسرّب للقالب. ووضع `--check` بيتحقق إن القالب
بيغطي كل مفاتيح `.env` بالظبط، وينفع يشتغل في CI.

## License

MIT — see [LICENSE](LICENSE).
