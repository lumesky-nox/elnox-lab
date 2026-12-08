# Shipped plugins and activation

The inventory enumerates tracked manifests in the plugin trees. Presence, discovery, selection and actual execution are separate.

1. Directory discovery scans bundled roots, user plugins, and the opted-in project directory. Package entry points use the `hermes_agent.plugins` group. Dedicated discovery owns certain categories. Later roots can override compatible earlier identities. [Entry points](../../hermes_cli/plugins_discovery.py#L66) · [Directory order](../../hermes_cli/plugins_discovery.py#L187) · [Collision precedence](../../hermes_cli/plugins_discovery.py#L219)
2. The gate checks retired legacy identities and explicit disables first. Exclusive categories such as memory have a separate selection path. Model-provider plugins register through their own discovery. [Gate](../../hermes_cli/plugins_discovery.py#L265) · [Provider discovery](../../providers/__init__.py)
3. Bundled backend plugins can load at discovery. Bundled platforms use deferred loaders and can import on selection. Standalone plugins ordinarily need `plugins.enabled`. An explicit disable wins. Backend registration is still different from invoking a remote feature. [Bundled/deferred rules](../../hermes_cli/plugins_discovery.py#L303) · [Lazy loader](../../hermes_cli/plugins_loader.py#L419)
4. Safe mode can skip discovery, and non-bundled plugins may run through a configured plugin host. Dynamic failures and missing dependencies are source-described and were never exercised. [Discovery startup](../../hermes_cli/plugins.py#L475) · [Host selection](../../hermes_cli/plugins_loader.py#L758)

Examples include memory adapters, inference providers, dashboard auth, platforms, web/search backends, media providers, secret/config backends and extension tooling. The shipped HTML, Electron, and embedded plugins use surface-specific capability gates. The repository alone cannot establish which plugin is active in anyone's profile.
