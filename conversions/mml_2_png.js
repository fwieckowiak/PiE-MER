const puppeteer = require("puppeteer");
const fs = require("fs");
const path = require("path");

async function convertMathMLToPNG(page, mathml, outputFile, dpi = 300) {
  const scaleFactor = dpi / 96;

  const htmlContent = `
  <html>
  <head>
    <script>
      window.MathJax = {
        loader: { load: ['input/mml', 'output/chtml'] },
        //options: { localStorage: undefined }, // disable localStorage by setting undefined
        startup: {
          ready: () => {
            MathJax.startup.defaultReady();
            MathJax.typesetPromise().then(() => {
              document.body.setAttribute("data-mathjax-done", "true");
            });
          }
        }
      };
    </script>
    <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/startup.js"></script>
    <style>
      body { display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
      #math { font-size: 11px; transform: scale(${scaleFactor}); transform-origin: top left; }
    </style>
  </head>
  <body>
    <div id="math">${mathml}</div>
  </body>
  </html>`;

  await page.setContent(htmlContent, { waitUntil: "domcontentloaded" });

  await page.waitForFunction(
    () => document.body.getAttribute("data-mathjax-done") === "true",
    { timeout: 30000 }
  );

  // Replace page.waitForTimeout (not supported in puppeteer 1.x) by a promise delay:
  await new Promise(resolve => setTimeout(resolve, 200));

  const element = await page.$("#math");
  const boundingBox = await element.boundingBox();

  if (!boundingBox) {
    console.error(`Failed to get bounding box for ${outputFile}`);
    return;
  }

  await page.setViewport({
    width: Math.ceil(boundingBox.width) + 20,
    height: Math.ceil(boundingBox.height) + 20,
    deviceScaleFactor: 1,
  });

  await element.screenshot({ path: outputFile });
}

async function processFiles(inputDir, outputDir) {
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  const files = fs.readdirSync(inputDir).filter((file) => file.endsWith(".mml"));

  const browser = await puppeteer.launch({
    args: ["--no-sandbox", "--disable-setuid-sandbox"],
  });
  const page = await browser.newPage();
  
  // Filtrer les logs de la page pour ignorer les warnings "parser-blocking"
  page.on("console", msg => {
    if (!msg.text().includes("parser-blocking")) {
      console.log("PAGE LOG:", msg.text());
    }
  });
  

  for (const file of files) {
    let mathml = fs.readFileSync(path.join(inputDir, file), "utf8");
    mathml = mathml.replace(/display="block"/g, "").replace(/display="inline"/g, "");

    const baseName = file.replace(".mml", "");
    const outputFileName = baseName.includes("_basic") ? baseName : `${baseName}_basic`;
    const outputFile = path.join(outputDir, `${outputFileName}.png`);

    try {
      await convertMathMLToPNG(page, mathml, outputFile);
      console.log(`Converted ${file} → ${outputFile}`);
    } catch (err) {
      console.error(`Failed to convert ${file}: ${err.message}`);
    }
  }

  await browser.close();
}

const args = process.argv.slice(2);
if (args.length < 1) {
  console.log("Usage: node convert_mml_to_png.js <input_folder> <output_folder>");
  process.exit(1);
}

const inputFolder = args[0];
const outputFolder = `${args[0]}_img`;

processFiles(inputFolder, outputFolder);
