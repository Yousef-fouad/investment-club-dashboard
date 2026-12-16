# Feedback from product testing

The Investment Club Research Dashboard was reviewed by two testers: Antonio during a professor-approved in-class exercise, and Sheikh Sabah Al Sabah independently outside the course. Both tested the version before the interface improvements. The reviews and their resulting changes are recorded separately below.

## Product tested

**Product:** Investment Club Research Dashboard

**Link:** https://investment-club-dashboard.onrender.com/

**Purpose:** Explore SEC-based historical revenue, net income and net profit margins for Apple, Microsoft, Alphabet, Amazon and NVIDIA using company/year filters, interactive charts and a natural-language AI research assistant.

## In-class group testing — Antonio

**Tester:** Antonio, OIM6301 classmate.

**Setting:** In class, with the professor's approval; before the dashboard's UI improvements.

| Testing item | Antonio's test and feedback |
| --- | --- |
| Input and actions tested | Selected a company, used the dashboard's browsing/navigation features, examined its company listings and financial information, and tested the AI assistant. |
| Expected outcome | Find the selected company's listing and financial data, navigate the interface easily, and use the AI feature to look up information. |
| Actual result | The dashboard displayed the selected company and associated financial information. Antonio was able to explore the interface and test the AI feature. No specific AI response text or error was recorded. |
| Questions asked | Why was this layout chosen? How could the arrangement and navigation make the website easier to use? |
| Suggestions (paraphrased) | Add more colour, improve the look and layout, make the dashboard more interactive, and make navigation and usability more intuitive. |
| What I changed | Improved the visual hierarchy, colour differentiation, interactive chart behaviour and responsive arrangement of dashboard elements. |
| What I learned | A working financial dashboard also needs a clear interface. Antonio emphasized usability, interaction and making information easy to find. |

**Reflection:** Antonio's feedback focused mainly on user interface design and the experience of navigating the website. The design changes were made after his test. His comments are summarized rather than represented as exact quotations.

## Independent external testing — Sheikh Sabah Al Sabah

**Tester:** Sheikh Sabah Al Sabah, independent external tester outside OIM6301.

**Position:** Assistant Director of the Financial Affairs Department, Amiri Diwan of Kuwait.

**Background:** Studied Finance at Gulf University for Science and Technology (GUST), Kuwait, and passed Level II of the CFA Programme.

**Setting:** Independently tested the deployed dashboard before the improvements, during the same testing period as Antonio's in-class review.

| Testing item | Sabah's test and feedback |
| --- | --- |
| Input and actions tested | Selected companies, explored specific financial metrics and historical charts, changed dashboard filters, and tested the AI assistant, including how it handles null or unavailable information. |
| Expected outcome | Consistent financial results across charts and tables, understandable interactions, and a clear AI response when requested information is missing or unsupported. |
| Actual result | Sabah explored the selected companies, financial figures and charts, and tested AI responses to missing or unsupported information. The exact AI prompts and responses were not retained. |
| Questions asked | How could the charts communicate their financial figures more clearly, and how should the AI communicate when the requested information is not available? |
| Suggestions (paraphrased) | Improve colour distinction and hover details, keep tables aligned with filter selections, improve smaller-screen layout, and handle null or unsupported AI queries with clearer explanations. |
| What I changed | Added distinct financial-metric colours and richer hover information, aligned data tables with active filters, improved responsive layout, and added clearer AI validation and error messages for unsupported companies, years and unavailable forecasts. |
| What I learned | Financial information needs to remain consistent across the dashboard, while the AI must communicate its limits clearly instead of providing misleading or unsupported results. |

### Improvements traced to the testing feedback

| Feedback area | Implemented response |
| --- | --- |
| Visual clarity | Revenue charts use blue, net income teal and net profit margins purple; comparison views distinguish the selected company from the others. |
| Interaction | Hover tooltips show company, year, metric and formatted values, with visual emphasis on hovered marks. |
| Table consistency | Financial tables follow the company, fiscal-year and metric filters, with an updating state when results refresh. |
| Usability | Responsive filter and table layout makes the dashboard easier to navigate at smaller widths. |
| AI null and unsupported requests | Validation and user-facing messages clarify unsupported companies or years and explain that forecasting is unavailable, rather than treating unsupported output as a valid financial answer. |

**Reflection:** The two testers emphasized different aspects of the same product. Antonio focused on interface usability and interactivity; Sabah assessed the financial presentation, data consistency and AI handling of missing or unsupported information. Their feedback informed the subsequent improvements. The descriptions here report the activities and observations confirmed by the testers; they do not invent specific stock selections, AI prompts or verbatim quotes.

## Reference

The [README](README.md) describes the deployed product, the independent external tester and the improvements made after testing.
