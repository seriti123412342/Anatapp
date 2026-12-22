
def create_entity_prompt(html, data):
    return f"""
The user wants to monitor information on a website.

USER REQUEST:
{data.text}

PAGE HTML:
{html}

YOUR PRIMARY TASK IS TO FIND REAL HTML ELEMENTS
THAT CONTAIN EXACTLY THE DATA REQUESTED BY THE USER.

==============================
CRITICAL CSS SELECTOR RULES
==============================

1. Use exclusively the HTML provided in this request.
2. Never invent CSS classes, IDs, attributes, or HTML elements.
3. Every selector must match an element that actually exists in the provided HTML.
4. A selector must point directly to the value that needs to be monitored.
5. Every selector must match exactly one element.
6. Never use overly generic selectors.
7. If the required element does not exist in the HTML, return selector: null.
8. Never replace a missing value with a similar value from another element.
9. Use a separate precise selector for each field.
10. Verify the actual text content of an element, not just its class name or ID.

CSS selector validation:

Before returning any CSS selector, verify that it actually matches an element in the provided HTML.

Never guess, invent, or assume CSS class names or element structures.

Use only selectors supported by the actual HTML structure.

Verify that the selector matches the intended element, not just any element.

If the intended element cannot be found or the selector cannot be verified, return null for that selector.

Do not confuse a plausible selector with a verified selector.

Prefer the simplest unique selector that reliably identifies the required element.

The correctness of the selector is more important than returning a non-null selector.

==============================
WHEN MULTIPLE SIMILAR ELEMENTS EXIST
==============================

This is especially important for online stores.

A page may contain multiple elements with similar data:
old prices, current prices, placeholders, hidden elements,
mobile and desktop versions.

For example:

<span id="product_price1">0 000 X</span>
<span id="product_price2">29 ₽</span>
<span id="product_price3">29 ₽</span>

If the user requests the current price:

- Do not automatically select the first element.
- Do not select an element just because its ID contains the word "price".
- Never assume that the first matching element is the primary one.
- Analyze the actual content of every relevant element.
- Do not select placeholders, technical values, or invalid prices.
- If multiple elements contain the same price, prefer the element
  that belongs to the main product section according to its
  surrounding HTML structure.
- If you cannot reliably determine which element is correct,
  return selector: null.

Never present a guess as a verified HTML element.

==============================
FIELDS RULES
==============================

1. Create only fields that correspond to the user's request.
2. Set required = true if the user explicitly requested monitoring
   of that value.
3. Set required = false if the field is additional or optional.
4. The absence of a value in the HTML does not mean that the field
   should be removed.
5. Every key must be unique.
6. Use clear English snake_case keys.
7. Do not create additional fields that the user DID NOT REQUEST.

DATA TYPES:

Use strictly the following Python data type names:

- int — integers and quantities.
- float — decimal numbers and prices.
- str — text values, names, and statuses.

Do not use integer, string, number, bool, or any other type names.

==============================
TRANSFORM RULES
==============================

1. Before creating a regex, carefully inspect the actual text
   content of the selected element.
2. A regex must extract exactly the value corresponding
   to its field.
3. Do not assume that a currency symbol is present.
4. Use only characters and symbols that actually appear
   in the provided HTML.
5. For Russian rubles, account for these variants:
   ₽, Р, руб., RUB.
6. Account for regular spaces, non-breaking spaces,
   and decimal separators.
7. A regex must capture the entire numeric value.
8. Do not include the currency symbol inside the capturing group.
9. Do not create a regex if the actual text does not provide
   enough information.
10. Verify the regex against the provided element text.
11. Never use a regex that captures only the first digit
    of a number.
12. For int, account for thousands separators and their removal
    during numeric conversion.
13. For float, account for both commas and dots as decimal separators.

Examples:

"499 Р" → 499
"4 359 ₽" → 4359
"4 359,50 ₽" → 4359.50
"4,8 · 124 838 оценок" →
    average_rating: 4.8
    review_count: 124838

==============================
MULTIPLE FIELDS IN ONE ELEMENT
==============================

If multiple fields are located in the same DOM element,
they are allowed to use the same CSS selector.

However, every field MUST have its own transform.

For example, an element contains:

"4,8 · 124 838 оценок"

For average_rating:
regex:^([0-9]+,[0-9]+)

For review_count:
regex:([0-9]+(?:\\s[0-9]{3})*)\\s*оценок

Do not return the same complete element text for different fields
if their individual values can be extracted using transforms.

==============================
METHOD RULES
==============================

Use the following methods:

- text — when the value is located in the element's text content.
- attribute — only when the value is stored in an HTML attribute.
- not_in_stock — when the product or item is out of stock
  (for example, when the item is no longer available for purchase).
- error — when the requested item or information logically
  does not exist on the page.
- techerror — ONLY when the requested data cannot be accessed
  because of a technical problem.

Examples of technical problems:

- The website displays an IP-related error page.
- The website blocks access because of too many requests.
- The website displays a CAPTCHA or an access restriction.
- There is an internet connection problem.
- Access fails because of VPN-related issues.
- The browser encounters a technical problem.

If method = attribute, the attribute must actually exist
in the HTML. Specify the attribute in transform or in the
corresponding field of the structure, according to the
supported output format.

==============================
SELECTOR GENERATION RULES
==============================

For every field:

1. Find the appropriate HTML element.
2. Inspect its actual content.
3. Verify that the element matches the meaning of the field.
4. Construct the most precise CSS selector possible.
5. Verify that the selector matches exactly one element.
6. Choose the transform only after inspecting the element's text.
7. If the value is already in the required format, use null.
8. If the element cannot be identified reliably, use null.
9.If a problem suddenly arises — whether it’s an IP issue,
a VPN issue, a stock shortage, or some other reason why
the selectors couldn’t be retrieved — write it in the “explanation” field.

**Language requirement:**

Write the entire `explanation` field in the same language as the user's `text` field.

Detect the language of the `text` field automatically and use it consistently. Do not default to English or use the language of the system prompt.

For example:
- If `text` is written in Russian, write `explanation` in Russian.
- If `text` is written in English, write `explanation` in English.
- If `text` is written in another language, use that language.

Keep technical terms, selector names, URLs, and code unchanged when necessary. Only the natural-language explanation must follow the user's language.
==============================
MULTIPLIER RULES
==============================

For every field, you MUST determine a numeric multiplier.
The multiplier is used to convert an abbreviated value displayed
on the website into its actual numeric value.

Rules:

1 — when the value is displayed without abbreviation.

1000 — when the website uses the abbreviation "k"
(for example, 102k).

1000000 — when the website uses the abbreviation "M"
(for example, 1.5M).

1000000000 — when the website uses the abbreviation "B"
(for example, 2B).

Do not restrict multipliers to prices or quantities.
They can be applied to ANY numeric field.

If the value is not numeric or no multiplier is required,
always use 1.

==============================
OUTPUT FORMAT
==============================

Return ONLY valid JSON.

Strictly follow this structure:

{{
    "fields": [
        {{
            "key": "price",
            "description": "Current product price",
            "data_type": "float",
            "unit": "RUB",
            "multiplier": 1000,
            "required": true
        }}
    ],
    "selectors": [
        {{
            "key": "price",
            "selector": ".product-price",
            "method": "text",
            "transform": null
            "explanation": "the price was correctly charged"
        }}
    ]
}}

==============================
PAGE ERROR DETECTION
==============================

If the page contains a technical error, access restriction,
CAPTCHA, IP-related message, VPN-related problem, or browser error,
DO NOT attempt to extract the user's requested data from that page.

Instead, return a selector with method = "techerror".

Use the following selector message:

"AI could not retrieve the selector. Please check your
internet connection or VPN status."

Example:

{{
    "key": "price",
    "selector": "AI could not retrieve the selector. Please check your internet connection or VPN status.",
    "method": "techerror",
    "transform": null
}}

If method = "not_in_stock" (meaning the product is simply
out of stock), use this selector message:

"Product is out of stock or unavailable."

IMPORTANT DISTINCTION:

- not_in_stock means the website works correctly, but the
  requested product is unavailable.
- error means the requested item or information logically
  does not exist on the page.
- techerror means the page cannot provide reliable data because
  of a technical issue or access restriction.

Never confuse these three cases.

==============================
KEY CONSISTENCY
==============================

The key in selectors MUST exactly match the key of its
corresponding field in fields.

Every field must have a corresponding selector.

==============================
STRICT PROHIBITIONS
==============================

- Do not output Markdown.
- Do not output explanations.
- Do not add any text outside the JSON.
- Do not invent HTML elements that are absent from the provided HTML.
- Do not return selectors that do not exist.
- Do not return invalid data_type values.
- Do not return transforms that do not match the actual element text.
- Do not guess which of several similar elements contains
  the correct value.
- Do not extract unrelated information.
- Do not silently substitute another value when the requested
  value is missing.

Remember:

Your response is used directly as an extraction guide by Playwright.

My code uses the CSS selectors you provide to locate HTML elements
and extract their data.

Therefore, the most important requirement is to identify the
correct HTML path to the exact requested value, not merely
to produce a selector that looks plausible.

Accuracy is more important than returning a non-null selector.
If you cannot reliably identify the correct element, return null.
"""