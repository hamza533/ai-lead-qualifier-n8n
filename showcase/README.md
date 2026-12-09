# LeadPilot showcase

The final portfolio material in one folder: the demo film and the screenshots.

## Demo film

**[leadpilot-demo.mp4](leadpilot-demo.mp4)**: 64 s, 1920×1080, with music. Open the file and use **View raw** (or download it) to play.

It walks through one lead:

1. A lead arrives through the hosted form.
2. The company is researched on the web, with every fact citing a page.
3. The model rates each criterion and code computes the score.
4. The draft reply goes to Slack, where a human approves it.
5. The email is sent and HubSpot is updated.
6. The real-key results.

A version without music, and the full-quality master, can be rendered from [`video/`](../video) (`npm run render:nobgm`). The short GIF for READMEs is [`docs/media/demo.gif`](../docs/media/demo.gif).

## Screenshots

1920×1080 frames in [`screenshots/`](screenshots); full-page versions in [`screenshots/full/`](screenshots/full).

| | |
|---|---|
| ![Landing](screenshots/01-landing.png) **01 Landing** | ![Lead form](screenshots/02-lead-form.png) **02 Lead form** |
| ![Research](screenshots/03-research.png) **03 Research with sources** | ![Scorecard](screenshots/04-scorecard.png) **04 Scorecard** |
| ![Approval](screenshots/05-approval.png) **05 Slack approval** | ![CRM and email](screenshots/06-crm-email.png) **06 Email sent, HubSpot updated** |
| ![Results](screenshots/07-results.png) **07 Real-key results** | |

## What these are

- **The screens are showcase designs** made in Google Stitch from the product's real flow. The product itself runs in n8n (form and workflows), Slack (approval) and HubSpot (CRM).
- **All data is synthetic.** "Harbor Logistics" and "Northwind Digital" are made up, and every domain is `.example`.
- **The numbers come from the real-key spot check** in [`eval/results-spotcheck.md`](../eval/results-spotcheck.md): 5 hot leads on real Gemini and Tavily, 5/5 scored hot, 9/9 draft claims traced to sources, a median of 81 s from form to approval request, and about $0.03 per lead.
- Sources and how to re-render everything: [`docs/ui/`](../docs/ui) (screens) and [`video/`](../video) (film).
