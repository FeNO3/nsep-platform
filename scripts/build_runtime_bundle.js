const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const files = [
  path.join(root, "js", "data.js"),
  path.join(root, "js", "imported-projects.js"),
  path.join(root, "js", "imported-sqtp-projects.js"),
  path.join(root, "js", "app.js")
];

const outputPaths = [
  path.join(root, "js", "runtime.js"),
  path.join(root, "js", "runtime-local.js"),
  path.join(root, "js", "runtime-local-20260527.js")
];

const stripModuleSyntax = (source, filePath) => {
  let text = source.replace(/^\uFEFF/, "");

  if (!filePath.endsWith("app.js")) {
    text = text.replace(/^export\s+const\s+/gm, "const ");
  }

  if (filePath.endsWith("app.js")) {
    text = text.replace(/^import[\s\S]*?from\s+"[^"]+";\r?\n/gm, "");
  }

  return text.trim();
};

const banner = [
  "/*",
  " * runtime bundle",
  " * Built for direct file:// usage so local HTML pages work without a dev server.",
  " * Source files: js/data.js, js/imported-projects.js, js/imported-sqtp-projects.js, js/app.js",
  " */",
  ""
].join("\n");

const bundle = banner + files.map((filePath) => stripModuleSyntax(fs.readFileSync(filePath, "utf8"), filePath)).join("\n\n") + "\n";

for (const outputPath of outputPaths) {
  fs.writeFileSync(outputPath, bundle, "utf8");
  console.log(`built=${outputPath}`);
}
