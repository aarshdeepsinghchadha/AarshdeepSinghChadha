<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/hero-small-dark.svg">
  <source media="(max-width: 600px)" srcset="./assets/hero-small-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
  <img src="./assets/hero-light.svg" width="100%" alt="Aarshdeep Singh Chadha, Senior Full-Stack Software Engineer. I build the systems behind the screen.">
</picture>

I build the systems **behind the screen** (APIs, Clean Architecture, data and AWS cloud) and the interfaces in front of them. Six years in, across teams in the US, Canada, South Africa, Russia and the UK.

Senior Executive Engineer at **Pacific Group of Companies**, leading a team of 6+ across AI/ML and enterprise web applications. Before that, four and a half years at **IndiaNIC** shipping Clean Architecture systems on .NET Core, Angular, AWS Lambda and Docker.

**[Portfolio](https://aarsh.arcinstinct.com/)** · **[Résumé](https://aarsh.arcinstinct.com/Aarshdeep-Singh-Chadha-Resume.pdf)** · **[LinkedIn](https://www.linkedin.com/in/aarshdeep-chadha-42051a222/)** · **[ascnyc29@gmail.com](mailto:ascnyc29@gmail.com)**

## Things I built, all live

These ship under **[ARC Instinct](https://arcinstinct.com/)**, my own studio. Free to use, click any of them.

<p align="center">
<a href="https://breakpoint.arcinstinct.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/breakpoint-dark.svg"><img src="./assets/breakpoint-light.svg" width="49%" alt="Breakpoint: load a system until it breaks"></picture></a>
<a href="https://hue.arcinstinct.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/hue-dark.svg"><img src="./assets/hue-light.svg" width="49%" alt="Hue: generative wallpaper studio, exports up to 5K"></picture></a>
<a href="https://toolbox.arcinstinct.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/toolbox-dark.svg"><img src="./assets/toolbox-light.svg" width="49%" alt="Toolbox: photo and PDF tools, nothing uploaded"></picture></a>
<a href="https://margin.arcinstinct.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/margin-dark.svg"><img src="./assets/margin-light.svg" width="49%" alt="Margin: offline notes, saved as plain Markdown"></picture></a>
<a href="https://walls.arcinstinct.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/walls-dark.svg"><img src="./assets/walls-light.svg" width="49%" alt="Walls: free wallpapers for phone and laptop"></picture></a>
<a href="https://rentbook.arcinstinct.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/rentbook-dark.svg"><img src="./assets/rentbook-light.svg" width="49%" alt="Rentbook: rent and tenant demo app with sample data"></picture></a>
</p>

Also from ARC: **[ARC Studio Theme](https://marketplace.visualstudio.com/items?itemName=arc-studio.arc-studio-theme)** for VS Code ([source](https://github.com/aarshdeepsinghchadha/arc-vscode-theme)).

## Shipped for clients

Most of my work lives in client repositories, so here is what it did rather than where it is.

- **AI Rent Reminder**: SMS rent reminders across time zones. AWS Lambda for data sync and cron-driven schedulers, SNS, Kafka, Redis, PostgreSQL, Angular 17.
- **ITR**: income tax management for Japanese residents in the US and Japan. .NET 8, Azure Functions, Dapper, DocuSign; 99%+ availability under production pressure.
- **HappySnappyLite**: rebuilt a legacy codebase into Onion Architecture with CQRS/MediatR; page load down ~30%.
- **AppleCinema**: ticketing and theater ERP at 1,000+ transactions a day; fixed POS payment failures, checkout success up ~25%.
- **Three production ML systems**: a productivity forecaster (SARIMAX + Prophet + LSTM), a natural-language-to-SQL generator (fine-tuned T5) and a multilingual RAG chatbot (LLaMA 3.3 + LlamaIndex + ChromaDB).
- **Delivery**: CI/CD on GitLab and Docker that cut average deployment time ~40%; systems serving 50k+ requests a day.

## One request, seven layers

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/stack-small-dark.svg">
  <source media="(max-width: 600px)" srcset="./assets/stack-small-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stack-dark.svg">
  <img src="./assets/stack-light.svg" width="100%" alt="One request moving through seven layers: client, edge, services, messaging, data, intelligence, platform.">
</picture>

<details>
<summary>The full stack, as text</summary>

| | Layer | Parts |
| --- | --- | --- |
| `00` | **Client** | Angular · React · Next.js · Astro · .NET Blazor · .NET MAUI · TypeScript · JavaScript · Tailwind CSS |
| `01` | **Edge** | Ocelot Gateway · Cloudflare · Stripe · PayPal · DocuSign · SendGrid · Cloudinary · SOAP · SolidWorks API |
| `02` | **Services** | C# · .NET Core · .NET MVC · CQRS / MediatR · **AWS Lambda** · Azure Functions · Node.js · Python |
| `03` | **Messaging** | Kafka · RabbitMQ · **AWS SNS** · Azure Service Bus · WebSockets |
| `04` | **Data** | PostgreSQL · MS SQL · MySQL · MongoDB · Redis · **AWS S3** · Elasticsearch · ChromaDB · Dapper · Firebase |
| `05` | **Intelligence** | TensorFlow / Keras · Hugging Face T5 · LlamaIndex · SARIMAX / Prophet · Pandas · Power BI · DAX · Dynamics 365 |
| `06` | **Platform** | **AWS** · Azure · Docker · Git · LaunchDarkly |

Also in the kit: Entity Framework, ASP.NET Core Identity, Minimal APIs, LINQ, NUnit.

</details>

## Writing

- [From www.google.com to 172.217.5.253: The Magic of DNS](https://aarshdeepchadha.vercel.app/devlog/magic-of-dns)
- [Kafka vs. RabbitMQ: Understanding the Differences](https://medium.com/@aarshdeepdev/kafka-vs-rabbitmq-understanding-the-differences-5b2c9827afc9)
- [Leveraging Ocelot API Gateway in a Clean Architecture .NET Project](https://medium.com/@aarshdeepdev/leveraging-ocelot-api-gateway-for-seamless-microservices-communication-in-my-latest-net-project-1a4858844973)
- [Elasticsearch with .NET Core Web API and Docker](https://medium.com/@aarshdeepdev/elasticsearch-with-net-core-web-api-and-docker-b9bf4237fc8f)

More on [Medium](https://medium.com/@aarshdeepdev) and [Dev.to](https://dev.to/aarshdeepdev), and shorter thoughts on [X](https://x.com/aarshdeepdev).

<details>
<summary>How this page moves</summary>

Every picture here is an SVG drawn with contribution-style squares and animated with plain CSS. No GIFs, no JavaScript, no third-party widgets. `python3 tools/build.py` draws them all again (`pip install uharfbuzz`). They stay still if your system asks for reduced motion.

The gallop is traced from [Lennart Rikk's rotoscoped horse](https://commons.wikimedia.org/wiki/File:Horse_gif.gif) (public domain). Type is [Archivo](https://github.com/Omnibus-Type/Archivo) (OFL).

</details>
