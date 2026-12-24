// Renders story.html to a 1080x1920 story image: node render.js [output.jpg]
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'story.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: process.argv[2] || 'story.jpg', type: 'jpeg', quality: 94 });
  await browser.close();
})();
