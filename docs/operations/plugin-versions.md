# Plugin versions

`infrastructure/jenkins/plugins.txt` names plugins and does not pin versions. The image build resolves versions. Treat the result as unpinned until you write down what was installed.

## Freeze after the first successful controller start

1. Sign in as `admin`.
2. Open Manage Jenkins, then Plugins, then Installed.
3. For each id in `plugins.txt`, copy the installed version.
4. Write `infrastructure/jenkins/plugins.lock.txt` with lines of `id:version`.
5. Review the file. Commit it when you are ready. The next image build should use that file instead of the unversioned list, which is a small edit you make on purpose in a later pass, not during the first boot.

An optional administrator script, run once from Manage Jenkins, then Script Console, prints the same data:

```groovy
Jenkins.instance.pluginManager.plugins.sort { it.shortName }.each {
    println "${it.shortName}:${it.version}"
}
```

The script console runs as the controller. Do not leave experimental scripts there. Do not grant other users access to it. The Installed plugins page is the better habit.

## Updates

Apply plugin updates in a branch, rebuild the controller image, and run the root pipeline. Read the plugin's changelog for the Pipeline steps you use. A major update of `workflow-cps` or `pipeline-model-definition` can change validation errors. That is a configuration or syntax issue to read, not a reason to skip tests.

## Plugins the curriculum relies on

| Id | Used for |
| --- | --- |
| configuration-as-code | `jenkins.yaml` |
| workflow-aggregator and pipeline-model-definition | Declarative and scripted pipelines |
| workflow-cps-global-lib | Shared libraries |
| git | Checkout |
| junit | Test reports |
| timestamper | `timestamps()` |
| ws-cleanup | `cleanWs` |
| credentials-binding and plain-credentials | Secret text |
| ssh-credentials | SSH keys, when you add them |
| matrix-auth | Baseline authorization |
| role-strategy | Phase 07, installed and not selected as the strategy yet |
| github and github-branch-source | Phase 06 |
| docker-workflow | Installed so you can read about it. The lab builds images with the Docker CLI |
| pipeline-utility-steps | `writeFile` is core; this plugin is available for later steps such as `readJSON` |
| antisamy-markup-formatter | Optional Safe HTML. The lab does not enable raw HTML |

The GitHub Checks plugin is not installed. Do not document a check run you have not seen.
