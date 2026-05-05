console.error("[compat] use `python3 tools/cli.py example generate-skeleton --example health_record`");
try {
  require("./examples/health_record/generate_thesis_skeleton.js");
} catch (error) {
  if (error && error.code === "MODULE_NOT_FOUND") {
    console.error(
      "bundled health_record example assets are unavailable in this checkout; " +
      "this compat entrypoint cannot run without tools/examples/health_record/."
    );
    process.exit(1);
  }
  throw error;
}
