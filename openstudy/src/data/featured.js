// Which cases the front page shows in full, and in what order.
//
// All ten cases now have a plain-language page with an interactive visualisation, and
// all ten pass the house rules. So nothing is hidden any more — but they are not shown
// at the same weight, for a reason worth writing down.
//
// A front page's job here is to get someone into ONE case, and the hook is a question
// that happens to be theirs. Four questions can be scanned at a glance and compared;
// ten becomes an index, and an eye slides off an index. /work/ already exists to be the
// index. So: four in full, with art and an answer, and the remaining six as a compact
// list where each one's QUESTION is the link text rather than its project title.
//
// Pagination was considered and rejected. It would hide six questions behind a click on
// the page that can least afford it — second-page click-through on a landing page is
// close to nil, which makes paginating the same as hiding. It also suits a reader who
// knows what they want, and this reader is browsing.
export const FEATURED = ["jakarta", "transit", "haze", "poverty"];

// Rice was in this set and is now in the list below. It and poverty make the same
// rhetorical move — "the satellite can do X but not Y" — so keeping both spent half the
// cards on one shape. Transit carries the strongest finding on the site for someone
// allocating a budget.
//
// The remaining questions are DERIVED, not listed. A hand-kept second list was the real
// staleness risk here: a count that goes stale is a wrong number, but a list that goes
// stale silently drops a whole case off the front page, and nothing looks broken. Adding
// an entry to data/cases.js is now enough to make it appear.

// Everything is linked now. Set this false to fall back to showing only FEATURED and
// suppressing every affordance that points at the rest — the review-one-at-a-time mode.
export const SHOW_REST = true;

export const isFeatured = (slug) => FEATURED.includes(slug);
