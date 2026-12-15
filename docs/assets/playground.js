(() => {
  const scriptUrl = new URL(document.currentScript.src);
  const assets = new URL(".", scriptUrl);
  const revision = scriptUrl.pathname.match(/playground\.([^.]+)\.js$/)?.[1] || "dev";
  const assetUrl = path => {
    const url = new URL(path, assets);
    url.searchParams.set("v", revision);
    return url;
  };
  const monacoBase = "https://cdn.jsdelivr.net/npm/monaco-editor@0.52.2/min/vs";
  let loading;
  let mountVersion = 0;
  let cleanup = () => {};

  class LspClient {
    constructor(worker, files) {
      this.worker = worker;
      this.files = files;
      this.nextId = 0;
      this.pending = new Map();
      this.diagnostics = () => {};
      this.settings = { python: { analysis: {
        // Pyright's default. Strict adds "type of X is unknown" follow-on
        // errors across the whole chain after one failed call, which buries
        // the argument-level diagnostic users need.
        typeCheckingMode: "standard",
        diagnosticMode: "openFilesOnly",
        extraPaths: ["/site-packages"],
        typeshedPaths: ["/typeshed-fallback"],
      } } };
      worker.addEventListener("message", event => this.receive(event.data));
    }

    receive(message) {
      if (message.type) return;
      if (message.id !== undefined && (message.result !== undefined || message.error)) {
        const pending = this.pending.get(message.id);
        if (!pending) return;
        this.pending.delete(message.id);
        if (message.error) pending.reject(new Error(message.error.message));
        else pending.resolve(message.result);
        return;
      }
      if (message.id !== undefined) {
        let result = null;
        if (message.method === "workspace/configuration") {
          result = (message.params?.items || []).map(item => {
            if (!item.section) return this.settings;
            return item.section.split(".").reduce((value, key) => value?.[key], this.settings) || {};
          });
        } else if (message.method === "workspace/workspaceFolders") {
          result = [{ uri: "file:///workspace", name: "Pysely playground" }];
        }
        this.worker.postMessage({ jsonrpc: "2.0", id: message.id, result });
        return;
      }
      if (message.method === "textDocument/publishDiagnostics") this.diagnostics(message.params);
    }

    request(method, params, token) {
      const id = ++this.nextId;
      const promise = new Promise((resolve, reject) => {
        this.pending.set(id, { resolve, reject });
        this.worker.postMessage({ jsonrpc: "2.0", id, method, params });
      });
      token?.onCancellationRequested(() => {
        this.worker.postMessage({ jsonrpc: "2.0", method: "$/cancelRequest", params: { id } });
      });
      return promise;
    }

    notify(method, params) {
      this.worker.postMessage({ jsonrpc: "2.0", method, params });
    }

    async initialize() {
      await this.request("initialize", {
        processId: null,
        rootUri: "file:///workspace",
        workspaceFolders: [{ uri: "file:///workspace", name: "Pysely playground" }],
        capabilities: {
          workspace: { configuration: true, workspaceFolders: true },
          textDocument: {
            completion: { contextSupport: true, completionItem: { snippetSupport: true, documentationFormat: ["markdown", "plaintext"], insertReplaceSupport: true, resolveSupport: { properties: ["documentation", "detail", "additionalTextEdits"] } } },
            hover: { contentFormat: ["markdown", "plaintext"] },
            publishDiagnostics: { versionSupport: true, relatedInformation: true, tagSupport: { valueSet: [1, 2] } },
            signatureHelp: { signatureInformation: { documentationFormat: ["markdown", "plaintext"], parameterInformation: { labelOffsetSupport: true } } },
            definition: { linkSupport: true },
          },
        },
        initializationOptions: {},
      });
      this.notify("initialized", {});
      this.notify("workspace/didChangeConfiguration", { settings: this.settings });
    }

    open(model) {
      this.notify("textDocument/didOpen", { textDocument: {
        uri: model.uri.toString(), languageId: "python", version: model.getVersionId(), text: model.getValue(),
      } });
    }

    change(model) {
      this.notify("textDocument/didChange", {
        textDocument: { uri: model.uri.toString(), version: model.getVersionId() },
        contentChanges: [{ text: model.getValue() }],
      });
    }

    close(model) {
      this.notify("textDocument/didClose", { textDocument: { uri: model.uri.toString() } });
    }

    // schema.pyi is written by `pysely typgen`, not by hand. The playground
    // regenerates it from the tables editor on every run and pushes it here so
    // Pyright checks the typed schema the tables actually produce.
    updateGenerated(text) {
      if (typeof text !== "string" || this.generated === text) return;
      const uri = "file:///workspace/schema.pyi";
      const version = (this.generatedVersion = (this.generatedVersion || 0) + 1);
      if (this.generated === undefined) {
        this.notify("textDocument/didOpen", { textDocument: { uri, languageId: "python", version, text } });
      } else {
        this.notify("textDocument/didChange", { textDocument: { uri, version }, contentChanges: [{ text }] });
      }
      this.generated = text;
      this.files["workspace/schema.pyi"] = text;
    }

    textRequest(method, model, position, token, extra = {}) {
      return this.request(method, {
        textDocument: { uri: model.uri.toString() },
        position: { line: position.lineNumber - 1, character: position.column - 1 },
        ...extra,
      }, token);
    }

    dispose() {
      for (const pending of this.pending.values()) pending.reject(new Error("Pyright stopped"));
      this.pending.clear();
      this.worker.terminate();
    }
  }

  const lspRange = range => ({
    startLineNumber: range.start.line + 1,
    startColumn: range.start.character + 1,
    endLineNumber: range.end.line + 1,
    endColumn: range.end.character + 1,
  });

  const markdown = value => typeof value === "string" ? value : value?.value || "";

  // Read-only views are static HTML, not editors: Monaco tokenizes once and we
  // lay the lines out with numbers. Token colors come from the active Monaco
  // theme, which scopes its rules under .monaco-editor.
  const renderCode = (element, text, language) => {
    const token = (element.dataset.render = String(Number(element.dataset.render || 0) + 1));
    return window.monaco.editor.colorize(text, language, { tabSize: 4 }).then(html => {
      if (element.dataset.render !== token) return;
      // Monaco emits non-breaking spaces; pre-wrap keeps plain ones and can
      // wrap on them, so long lines break between words, not inside them.
      const lines = html.replace(/&nbsp;|\u00a0/g, " ").split(/<br\s*\/?>/);
      if (lines.length > 1 && lines[lines.length - 1] === "") lines.pop();
      element.innerHTML = lines.map((line, index) =>
        `<div class="pysely-code__line"><span class="pysely-code__number">${index + 1}</span><span class="pysely-code__text">${line || " "}</span></div>`,
      ).join("");
    });
  };

  async function startIntelligence(monaco, models, status, retry) {
    const startedAt = performance.now();
    let client;
    let worker;
    const disposables = [];
    const readonlyModels = [];
    status.textContent = "Loading Python suggestions";
    status.setAttribute("aria-busy", "true");
    retry.hidden = true;
    try {
      const [manifestResponse, typeshedResponse] = await Promise.all([
        fetch(assetUrl("intelligence/manifest.json")),
        fetch(assetUrl("intelligence/typeshed-fallback.zip")),
      ]);
      if (!manifestResponse.ok || !typeshedResponse.ok) throw new Error("Could not load Pyright assets");
      const manifest = await manifestResponse.json();
      const typeshed = await typeshedResponse.arrayBuffer();
      const files = {
        ...manifest.files,
        "workspace/schema.py": models[0].getValue(),
        "workspace/query.py": models[1].getValue(),
      };
      worker = new Worker(assetUrl("intelligence/pyright-worker.js"));
      await new Promise((resolve, reject) => {
        const timeout = setTimeout(() => reject(new Error("Pyright startup timed out")), 20000);
        const onMessage = event => {
          if (event.data.type === "loaded") {
            worker.postMessage({ type: "bootstrap", files, typeshed }, [typeshed]);
          } else if (event.data.type === "ready") {
            clearTimeout(timeout);
            worker.removeEventListener("message", onMessage);
            resolve();
          } else if (event.data.type === "failed") {
            clearTimeout(timeout);
            reject(new Error(event.data.message));
          }
        };
        worker.addEventListener("message", onMessage);
        worker.addEventListener("error", event => reject(new Error(`${event.message} (${event.filename}:${event.lineno}:${event.colno})`)), { once: true });
      });
      client = new LspClient(worker, files);
      client.diagnostics = params => {
        const model = monaco.editor.getModel(monaco.Uri.parse(params.uri));
        if (!model) return;
        const generatedUri = model.uri.path === "/workspace/schema.pyi";
        if (!generatedUri && params.version && params.version < model.getVersionId()) return;
        monaco.editor.setModelMarkers(model, "pyright", params.diagnostics.map(item => ({
          ...lspRange(item.range), message: item.message, code: item.code,
          severity: [0, monaco.MarkerSeverity.Error, monaco.MarkerSeverity.Warning, monaco.MarkerSeverity.Info, monaco.MarkerSeverity.Hint][item.severity || 4],
          tags: item.tags,
          relatedInformation: item.relatedInformation?.map(info => ({
            resource: monaco.Uri.parse(info.location.uri),
            ...lspRange(info.location.range), message: info.message,
          })),
        })));
      };
      await client.initialize();
      models.slice(0, 2).forEach(model => client.open(model));

      const owned = model => model.uri.path.startsWith("/workspace/");
      disposables.push(monaco.languages.registerCompletionItemProvider("python", {
        triggerCharacters: [".", "[", "\"", "'"],
        provideCompletionItems: async (model, position, context, token) => {
          if (!owned(model)) return { suggestions: [] };
          const version = model.getVersionId();
          const result = await client.textRequest("textDocument/completion", model, position, token, { context: {
            triggerKind: context.triggerKind, triggerCharacter: context.triggerCharacter,
          } });
          if (!result || version !== model.getVersionId()) return { suggestions: [] };
          const source = Array.isArray(result) ? { items: result, isIncomplete: false } : result;
          return { incomplete: source.isIncomplete, suggestions: source.items.map(item => {
            const edit = item.textEdit;
            const range = edit?.insert && edit?.replace
              ? { insert: lspRange(edit.insert), replace: lspRange(edit.replace) }
              : edit?.range ? lspRange(edit.range) : undefined;
            return {
              label: item.label, kind: item.kind || monaco.languages.CompletionItemKind.Text,
              detail: item.detail, documentation: markdown(item.documentation), sortText: item.sortText,
              filterText: item.filterText, insertText: edit?.newText || item.insertText || item.label,
              range, commitCharacters: item.commitCharacters,
              insertTextRules: item.insertTextFormat === 2 ? monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet : undefined,
              additionalTextEdits: item.additionalTextEdits?.map(textEdit => ({ range: lspRange(textEdit.range), text: textEdit.newText })),
              _lsp: item,
            };
          }) };
        },
        resolveCompletionItem: async (item, token) => {
          if (!item._lsp) return item;
          const resolved = await client.request("completionItem/resolve", item._lsp, token);
          return { ...item, detail: resolved.detail, documentation: markdown(resolved.documentation) };
        },
      }));
      disposables.push(monaco.languages.registerHoverProvider("python", {
        provideHover: async (model, position, token) => {
          if (!owned(model)) return null;
          const result = await client.textRequest("textDocument/hover", model, position, token);
          if (!result) return null;
          const contents = Array.isArray(result.contents) ? result.contents : [result.contents];
          return { range: result.range && lspRange(result.range), contents: contents.map(item => ({ value: markdown(item) })) };
        },
      }));
      disposables.push(monaco.languages.registerSignatureHelpProvider("python", {
        signatureHelpTriggerCharacters: ["(", ","],
        provideSignatureHelp: async (model, position, token, context) => {
          if (!owned(model)) return null;
          const value = await client.textRequest("textDocument/signatureHelp", model, position, token, { context });
          return value ? { value, dispose() {} } : null;
        },
      }));
      disposables.push(monaco.languages.registerDefinitionProvider("python", {
        provideDefinition: async (model, position, token) => {
          if (!owned(model)) return null;
          const result = await client.textRequest("textDocument/definition", model, position, token);
          if (!result) return null;
          const definitions = Array.isArray(result) ? result : [result];
          return definitions.map(item => {
            const uri = item.targetUri || item.uri;
            const path = monaco.Uri.parse(uri).path.slice(1);
            if (!monaco.editor.getModel(monaco.Uri.parse(uri)) && files[path] !== undefined) {
              readonlyModels.push(monaco.editor.createModel(files[path], "python", monaco.Uri.parse(uri)));
            }
            return item.targetUri
              ? { uri: monaco.Uri.parse(uri), range: lspRange(item.targetRange), targetSelectionRange: lspRange(item.targetSelectionRange), originSelectionRange: item.originSelectionRange && lspRange(item.originSelectionRange) }
              : { uri: monaco.Uri.parse(uri), range: lspRange(item.range) };
          });
        },
      }));
      models.slice(0, 2).forEach(model => disposables.push(model.onDidChangeContent(() => client.change(model))));
      status.textContent = `Python suggestions ready · Pyright ${manifest.pyrightVersion}`;
      status.setAttribute("aria-busy", "false");
      status.dataset.startupMs = String(Math.round(performance.now() - startedAt));
      return {
        update: text => client.updateGenerated(text),
        async inspect(fields) {
          const lines = models[1].getValue().split("\n");
          lines.push("", "async def __inspect_result() -> None:", "    result = await query.execute_take_first_or_throw()");
          const positions = fields.map((key, i) => {
            lines.push("    field_" + i + " = result[" + JSON.stringify(key) + "]");
            return {lineNumber: lines.length, column: 6};
          });
          const probe = monaco.editor.createModel(lines.join("\n"), "python", monaco.Uri.parse("file:///workspace/probe_" + crypto.randomUUID() + ".py"));
          client.open(probe);
          try {
            return await Promise.all(positions.map(async (pos, i) => {
              const hover = await client.textRequest("textDocument/hover", probe, pos);
              const match = markdown(hover?.contents).match(/field_\d+: (.+)/);
              return fields[i] + "  ·  " + (match?.[1] || "unknown");
            }));
          } finally { client.close(probe); probe.dispose(); }
        },
        dispose: () => {
          models.slice(0, 2).forEach(model => client.close(model));
          disposables.forEach(item => item.dispose());
          readonlyModels.forEach(model => model.dispose());
          client.dispose();
        },
      };
    } catch (failure) {
      client?.dispose();
      if (!client) worker?.terminate();
      disposables.forEach(item => item.dispose());
      status.textContent = `Python suggestions unavailable · ${failure.message || failure}`;
      status.setAttribute("aria-busy", "false");
      retry.hidden = false;
      throw failure;
    }
  }

  function loadEditor() {
    loading ??= new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = `${monacoBase}/loader.js`;
      script.onerror = () => reject(new Error("Could not load the code editor."));
      script.onload = () => {
        window.MonacoEnvironment = {
          getWorkerUrl: () => URL.createObjectURL(new Blob([
            `self.MonacoEnvironment={baseUrl:${JSON.stringify(monacoBase + "/../")}};importScripts(${JSON.stringify(monacoBase + "/base/worker/workerMain.js")});`,
          ], { type: "text/javascript" })),
        };
        window.require.config({ paths: { vs: monacoBase } });
        window.require(["vs/editor/editor.main"], resolve, reject);
      };
      document.head.append(script);
    }).catch(error => {
      loading = undefined;
      throw error;
    });
    return loading;
  }

  async function mount() {
    const version = ++mountVersion;
    cleanup();
    const root = document.querySelector("#playground-workbench");
    if (!root) return;
    const status = root.querySelector("#playground-status");
    const error = root.querySelector("#playground-error");
    try {
      const [, schemaResponse, queryResponse] = await Promise.all([
        loadEditor(), fetch(assetUrl("examples/schema.py")), fetch(assetUrl("examples/query.py")),
      ]);
      if (!root.isConnected || version !== mountVersion) return;
      if (!schemaResponse.ok || !queryResponse.ok) throw new Error("Could not load the example files");
      const examples = await Promise.all([schemaResponse.text(), queryResponse.text()]);
      const monaco = window.monaco;
      const options = { automaticLayout: true, minimap: { enabled: false }, fontSize: 14, scrollBeyondLastLine: false,
        scrollbar: { alwaysConsumeMouseWheel: false, vertical: "visible", horizontal: "visible", verticalScrollbarSize: 10, horizontalScrollbarSize: 10 },
        padding: { top: 12 }, tabSize: 4, wordWrap: "on", fixedOverflowWidgets: true,
        quickSuggestions: { other: true, comments: false, strings: true }, wordBasedSuggestions: "off" };
      const schemaUri = monaco.Uri.parse("file:///workspace/schema.py");
      const queryUri = monaco.Uri.parse("file:///workspace/query.py");
      const generatedUri = monaco.Uri.parse("file:///workspace/schema.pyi");
      monaco.editor.getModel(schemaUri)?.dispose();
      monaco.editor.getModel(queryUri)?.dispose();
      monaco.editor.getModel(generatedUri)?.dispose();
      const models = [
        monaco.editor.createModel(examples[0], "python", schemaUri),
        monaco.editor.createModel(examples[1], "python", queryUri),
      ];
      const sqlView = root.querySelector("#playground-sql");
      sqlView.textContent = "";
      const sqlCode = document.createElement("pre");
      sqlCode.className = "monaco-editor pysely-code";
      sqlCode.setAttribute("aria-label", "compiled SQL");
      sqlView.append(sqlCode);
      const showSql = text => renderCode(sqlCode, text, "sql");
      // The generated module. The model backs go-to-definition and diagnostics;
      // the viewer is static highlighted HTML, not a fourth editor, so it costs
      // nothing while scrolling.
      const generatedModel = monaco.editor.createModel("# Run to generate schema.pyi", "python", generatedUri);
      const generatedView = root.querySelector("#playground-generated");
      const generatedCode = root.querySelector("#playground-generated-code");
      let renderedGenerated;
      const showGenerated = () => {
        if (generatedView.hidden) return;
        const text = generatedModel.getValue();
        if (renderedGenerated === text) return;
        renderedGenerated = text;
        renderCode(generatedCode, text, "python");
      };
      // Output tabs: compiled SQL, or the generated module.
      const tabs = [...root.querySelectorAll(".pysely-tab")];
      const selectTab = tab => {
        for (const item of tabs) {
          const selected = item === tab;
          item.setAttribute("aria-selected", String(selected));
          root.querySelector(`#${item.getAttribute("aria-controls")}`).hidden = !selected;
        }
        showGenerated();
      };
      tabs.forEach(tab => tab.addEventListener("click", () => selectTab(tab)));
      for (const name of ["schema", "query"]) root.querySelector(`#playground-${name}`).textContent = "";
      const editors = ["schema", "query"].map((name, index) => monaco.editor.create(
        root.querySelector(`#playground-${name}`), { ...options, model: models[index], ariaLabel: `${name} editor` },
      ));
      const fitEditors = () => {
        if (window.innerWidth <= 1000) {
          root.style.removeProperty("--pysely-editor-height");
          return;
        }
        // Size the editors so the whole workbench ends at the bottom of the viewport.
        const workbench = root.getBoundingClientRect();
        const editorHeight = root.querySelector("#playground-query").getBoundingClientRect().height;
        const chrome = workbench.height - editorHeight;
        const top = workbench.top + window.scrollY;
        const height = Math.max(260, Math.floor(window.innerHeight - top - chrome - 17));
        root.style.setProperty("--pysely-editor-height", `${height}px`);
      };
      const resize = new ResizeObserver(fitEditors);
      for (const part of root.querySelectorAll(".pysely-playground__toolbar, .pysely-playground__parameters, #playground-problems, #playground-error, #playground-review")) resize.observe(part);
      fitEditors();
      window.addEventListener("resize", fitEditors);
      const theme = () => monaco.editor.setTheme(document.body.dataset.mdColorScheme === "slate" ? "vs-dark" : "vs");
      theme();
      const observer = new MutationObserver(theme);
      observer.observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
      const runButton = root.querySelector("#playground-run");
      const stopButton = root.querySelector("#playground-stop");
      const dialect = root.querySelector("#playground-dialect");
      const intelligenceStatus = root.querySelector("#playground-intelligence-status");
      const intelligenceRetry = root.querySelector("#playground-intelligence-retry");
      let stopIntelligence = () => {};
      let pushGenerated = () => {};
      let generated;
      let worker;
      let id = 0;
      let timer;
      let busy = false;
      let pending = false;

      const el = name => root.querySelector("#playground-" + name);
      const gallery = el("example");
      const embedded = window.parent !== window && new URLSearchParams(location.search).get("demo") === "1";
      document.documentElement.classList.toggle("py-embedded", embedded);
      const feedback = el("feedback");
      const output = el("results");
      const types = el("types");
      const samples = {
        nullable: 'db.select_from("person").left_join("pet", "owner_id", "person.id").select("person.id").select_as("pet.name", "pet_name")',
        select: 'db.select_from("person").select("id").select("first_name").where("status", "=", "active")',
        aggregate: 'db.select_from("pet").select("owner_id").aggregate("count", "*", "pets").group_by("owner_id")',
        cte: 'db.select_from("person").select("id").select("first_name").where("status", "=", "active").as_cte("active_people").where("id", ">", 1)',
        insert: 'db.insert_into("person").values({"first_name": "Lin", "status": "active"}).returning("id").returning("first_name")',
        upsert: 'db.insert_into("person").values({"id": 1, "first_name": "Augusta", "status": "active"}).on_conflict("id", update=["first_name"]).returning("first_name")',
        transaction: 'db.update_table("person").set({"status": "inactive"}).where("id", "=", 1)',
        error: 'db.select_from("person").select("id").where("status", "=", "paused")',
      };
      const sample = key => {
        if (!Object.hasOwn(samples, key)) return examples[1];
        const prefix = examples[1].split("# Try it:")[0];
        const expr = samples[key].replaceAll(").", ")\n    .");
        const tx = key === "transaction" ? '\n\nasync def apply() -> None:\n    async with db.transaction() as tx:\n        await tx.update_table("person").set({"status": "inactive"}).where("id", "=", 1).execute()\n' : "";
        return prefix + "query = (\n    " + expr + "\n)\ncompiled = query.compile()\n" + tx;
      };
      const key = "pysely:draft:1";
      const snapshot = () => JSON.stringify([models[0].getValue(), models[1].getValue(), dialect.value]);
      let review = false;
      let replacing = false;
      let lastSql = "";
      let inspectTypes;
      let fields = [];
      let probeId = 0;
      const showTypes = async () => {
        const current = ++probeId;
        types.textContent = fields.length ? "Checking result keys…" : "Select or return columns to inspect their types.";
        if (!inspectTypes || !fields.length || types.hidden) return;
        try {
          const lines = await inspectTypes(fields);
          if (current === probeId) types.textContent = lines.join("\n");
        } catch {
          if (current === probeId) types.textContent = "Types unavailable. Check suggestions and the query variable.";
        }
      };
      el("tab-types").addEventListener("click", showTypes);
      const showResults = result => {
        output.replaceChildren();
        if (!result) {
          output.textContent = "Use Run SQLite to try this query on sample data.";
          return;
        }
        if (!result.columns.length) {
          output.textContent = result.affected + " row(s) affected";
        } else {
          const table = document.createElement("table");
          for (const [i, values] of [result.columns, ...result.rows].entries()) {
            const tr = table.insertRow();
            for (const value of values) {
              const cell = document.createElement(i ? "td" : "th");
              cell.textContent = value === null ? "NULL" : String(value);
              tr.append(cell);
            }
          }
          output.append(table, result.truncated ? "Showing first 100 rows" : result.rows.length + " row(s)");
        }
        selectTab(el("tab-results"));
      };
      function jump(model, lineNumber, column = 1) {
        const editor = editors[models.indexOf(model)];
        editor.setPosition({lineNumber, column});
        editor.revealLineInCenter(lineNumber);
        editor.focus();
      }
      const problems = monaco.editor.onDidChangeMarkers(() => {
        const list = el("problems");
        list.replaceChildren();
        for (const model of models) {
          const markers = monaco.editor.getModelMarkers({resource: model.uri, owner:"pyright"});
          for (const item of markers) {
            const button = document.createElement("button");
            button.textContent = model.uri.path.split("/").pop() + ":" + item.startLineNumber + " · " + item.message;
            button.onclick = () => jump(model, item.startLineNumber, item.startColumn);
            list.append(button);
          }
        }
      });
      async function copy(text) {
        try {
          await navigator.clipboard.writeText(text);
          feedback.textContent = "Copied";
        } catch {
          window.prompt("Copy this text", text);
        }
      }
      el("copy").onclick = () => copy(lastSql);
      el("share").onclick = () => {
        const url = new URL(location.pathname, location.origin);
        url.hash = "code=" + encodeURIComponent(snapshot());
        if (url.href.length > 64000) { feedback.textContent = "Example too large to share"; return; }
        copy(url.href);
      };
      function loadFiles(files, untrusted) {
        if (!Array.isArray(files) || files.length !== 3 || !files.every(x => typeof x === "string") ||
            !["sqlite","mysql","postgres"].includes(files[2])) throw new Error("Invalid playground files");
        stop();
        review = untrusted;
        el("review").hidden = !review;
        replacing = true;
        models[0].setValue(files[0]);
        models[1].setValue(files[1]);
        dialect.value = files[2];
        replacing = false;
        if (review) {
          gallery.value = "draft";
          status.textContent = "Review before running";
          showSql("-- Review Python before running");
          el("parameters").textContent = "[]";
          error.hidden = true;
          el("execute").disabled = false;
          el("copy").disabled = true;
          fields = [];
          showTypes();
          showResults();
        }
        selectTab(el("tab-sql"));
      }
      function loadExample() {
        if (!gallery.value || gallery.value === "draft") gallery.value = "join";
        loadFiles([examples[0], sample(gallery.value), dialect.value], false);
      }
      function restore(encoded) {
        try { loadFiles(JSON.parse(encoded), true); }
        catch { feedback.textContent = "Could not read this draft"; }
      }
      try {
        el("restore").hidden = !localStorage.getItem(key);
        el("restore").onclick = () => restore(localStorage.getItem(key));
      } catch { el("restore").hidden = true; }
      const requested = new URLSearchParams(location.search).get("example");
      if (embedded) {
        gallery.value = "select";
        loadExample();
      } else if (location.hash.startsWith("#code=")) {
        restore(new URLSearchParams(location.hash.slice(1)).get("code"));
      } else if (Object.hasOwn(samples, requested)) {
        gallery.value = requested;
        loadExample();
      }

      function run(execute = false) {
        if (review) return;
        el("execute").disabled = true;
        el("copy").disabled = true;
        if (execute) dialect.value = "sqlite";
        clearTimeout(timer);
        if (busy) { pending = true; return; }
        busy = true;
        runButton.disabled = true;
        stopButton.disabled = false;
        status.textContent = worker ? "Compiling" : "Loading Python";
        status.setAttribute("aria-busy", "true");
        error.hidden = true;
        if (!worker) {
          worker = new Worker(assetUrl("playground-worker.js"), { type: "module" });
          const eventWorker = worker;
          worker.onmessage = ({ data }) => {
            if (data.id !== id || !worker || worker !== eventWorker) return;
            busy = false;
            runButton.disabled = false;
            stopButton.disabled = true;
            status.setAttribute("aria-busy", "false");
            el("execute").disabled = false;
            if (data.schema && data.schema !== generatedModel.getValue()) {
              generated = data.schema;
              pushGenerated(generated);
              generatedModel.setValue(generated);
              showGenerated();
            } else if (!data.schema && data.error) {
              // schema.py did not generate: Pyright keeps the last good module,
              // and the view says so rather than passing it off as current.
              generatedModel.setValue(`# Not regenerated: ${data.error.split("\n")[0]}\n${generated || ""}`);
              showGenerated();
            }
            fields = data.fields || [];
            showTypes();
            showResults(data.results);
            if (data.error) {
              status.textContent = "Check your code";
              error.textContent = (data.file ? data.file + ":" + data.line + " · " : "") + data.error;
              error.onclick = () => jump(models[data.file === "schema.py" ? 0 : 1], data.line || 1);
              error.hidden = false;
              showSql("-- Fix the error to compile this query.");
              root.querySelector("#playground-parameters").textContent = "[]";
            } else {
              status.textContent = "Compiled";
              error.textContent = "";
              error.hidden = true;
              showSql(data.sql);
              lastSql = data.sql + "\n-- Parameters: " + JSON.stringify(data.parameters);
              el("copy").disabled = false;
              root.querySelector("#playground-parameters").textContent = JSON.stringify(data.parameters);
            }
            if (pending) { pending = false; run(); }
          };
          worker.onerror = (event) => {
            if (worker !== eventWorker) return;
            stop();
            status.textContent = "Could not start Python";
            status.setAttribute("aria-busy", "false");
            error.textContent = event.message;
            error.hidden = false;
          };
        }
        worker.postMessage({ id: ++id, execute, tables: models[0].getValue(), query: models[1].getValue(), dialect: dialect.value });
      }

      function stop() {
        clearTimeout(timer);
        worker?.terminate();
        worker = undefined;
        busy = pending = false;
        runButton.disabled = false;
        stopButton.disabled = true;
        el("execute").disabled = false;
        status.textContent = "Stopped";
        status.setAttribute("aria-busy", "false");
      }

      const subscriptions = models.slice(0, 2).map(model => model.onDidChangeContent(() => {
        clearTimeout(timer);
        if (replacing || review) return;
        feedback.textContent = "";
        if (embedded) { timer = setTimeout(run, 600); return; }
        try { localStorage.setItem(key, snapshot()); el("restore").hidden = false; fitEditors(); } catch { feedback.textContent = "Local storage unavailable"; }
        el("copy").disabled = true;
        timer = setTimeout(run, 600);
      }));
      const explicitRun = execute => {
        if (review && !confirm("Run both Python files in your browser? Only continue if you trust the code.")) return;
        review = false;
        el("review").hidden = true;
        run(execute);
      };
      runButton.onclick = () => explicitRun(false);
      el("execute").onclick = () => explicitRun(true);
      stopButton.onclick = stop;
      dialect.onchange = () => {
        if (!review && !embedded) {
          try { localStorage.setItem(key, snapshot()); el("restore").hidden = false; }
          catch { feedback.textContent = "Local storage unavailable"; }
        }
        run();
      };
      gallery.onchange = el("reset").onclick = () => { loadExample(); run(); };
      editors[1].addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, () => explicitRun(false));
      const loadIntelligence = () => {
        stopIntelligence();
        pushGenerated = () => {};
        return startIntelligence(monaco, models, intelligenceStatus, intelligenceRetry)
          .then(async intelligence => {
            if (!root.isConnected || version !== mountVersion) intelligence.dispose();
            else {
              stopIntelligence = intelligence.dispose;
              pushGenerated = intelligence.update;
              inspectTypes = intelligence.inspect;
              showTypes();
              if (generated) pushGenerated(generated);
              if (embedded && models[1].getValue() === sample("select")) {
                const editor = editors[1];
                const model = models[1];
                const start = model.getValue().indexOf('"first_name"') + 1;
                const point = model.getPositionAt(start);
                editor.revealLineInCenter(point.lineNumber);
                const before = model.getVersionId();
                const range = new monaco.Range(point.lineNumber, point.column, point.lineNumber, point.column + 10);
                const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
                if (!reduced) {
                  editor.setSelection(range);
                  await new Promise(resolve => setTimeout(resolve, 550));
                  if (model.isDisposed() || before !== model.getVersionId() || editor.hasTextFocus()) return;
                  editor.executeEdits("demo", [{range, text:"f"}]);
                  editor.setPosition(model.getPositionAt(start + 1));
                } else editor.setPosition(point);
                editor.trigger("demo", "editor.action.triggerSuggest", {});
                if (!reduced) {
                  const versionAtSuggestion = model.getVersionId();
                  setTimeout(() => {
                    if (model.isDisposed() || model.getVersionId() !== versionAtSuggestion || editor.hasTextFocus()) return;
                    editor.trigger("demo", "hideSuggestWidget", {});
                    editor.executeEdits("demo", [{range: new monaco.Range(point.lineNumber, point.column, point.lineNumber, point.column + 1), text:"first_name"}]);
                  }, 3000);
                }
              }
            }
          })
          .catch(failure => { console.error("Could not start Pyright", failure); });
      };
      intelligenceRetry.onclick = loadIntelligence;
      const initial = setTimeout(() => loadIntelligence().finally(() => {
        if (root.isConnected && version === mountVersion && !busy && !worker) run();
      }), 500);
      cleanup = () => { resize.disconnect(); clearTimeout(initial); problems.dispose(); stop(); stopIntelligence(); pushGenerated = () => {}; generatedModel.dispose(); observer.disconnect(); window.removeEventListener("resize", fitEditors); subscriptions.forEach(item => item.dispose()); editors.forEach(editor => editor.dispose()); models.forEach(model => model.dispose()); };

    } catch (failure) {
      status.textContent = "Could not load playground";
      status.setAttribute("aria-busy", "false");
      error.textContent = String(failure);
      error.hidden = false;
    }
  }
  if (typeof document$ !== "undefined") document$.subscribe(mount);
  else mount();
})();
