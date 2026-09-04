# Using the logo, and hiding the wordmark on mobile

`logo-stacked.svg` is the logo. `logo-mark.svg` is the mark alone — what a phone shows.

## The wrinkle: "mobile" cannot be decided inside the SVG

A media query written inside an SVG evaluates against **that file's own rendered width**,
not the device's. So `logo-stacked.svg` carries `@media (max-width: 130px)`, which drops
the wordmark when the logo itself is drawn small — correct, useful, and *not* the same
thing as "on a phone". Put a 200px-wide logo on a 390px phone and the SVG still sees
200px, so the text stays.

Deciding by device is the page's job, not the asset's. Two lines of CSS:

```html
<a class="logo" href="/">
  <img class="logo-full" src="/brand/logo-stacked.svg" alt="openstudy.id" width="200" height="116">
  <img class="logo-mark" src="/brand/logo-mark.svg"    alt="openstudy.id" width="64"  height="64">
</a>
```

```css
.logo-mark { display: none; }
@media (max-width: 700px) {          /* the site's own breakpoint */
  .logo-full { display: none; }
  .logo-mark { display: block; }
}
```

Only one `alt` is read at a time because the other is `display: none`, so a screen reader
hears the name once.

Cheaper still, if it is going into the site's header where the CSS already exists: inline
the mark and put the words in a span, then hide the span. No second request, and the
wordmark stays live text that inherits the page's colour.

```css
@media (max-width: 700px) { .brand .words { display: none; } }
```

## Sizes

Stacked lockup: don't draw it under **130px wide** — below that the wordmark falls under
8px tall. Use `logo-mark.svg` instead of shrinking further. Clear space of the mark's
radius on every side, as with the horizontal lockups.
