// Runs after startup and refuses an unsecured controller.
// Disabling the setup wizard is safe only when this configuration still
// enables authentication and a real authorization strategy.
// Do not delete this script to make the controller start.

import io.jenkins.plugins.casc.ConfigurationAsCode
import jenkins.model.Jenkins

println 'TaskFlow lab: applying Configuration as Code and checking security.'

ConfigurationAsCode.get().configure()

Jenkins jenkins = Jenkins.get()

if (!jenkins.isUseSecurity()) {
    throw new IllegalStateException(
        'Refusing to finish startup: Jenkins security is disabled. ' +
        'Restore infrastructure/jenkins/casc/jenkins.yaml and restart.'
    )
}

String realmName = jenkins.getSecurityRealm().getClass().getName()
if (realmName.contains('None')) {
    throw new IllegalStateException(
        "Refusing to finish startup: security realm is ${realmName}."
    )
}

String authName = jenkins.getAuthorizationStrategy().getClass().getName()
if (authName.contains('Unsecured')) {
    throw new IllegalStateException(
        "Refusing to finish startup: authorization strategy is ${authName}."
    )
}

println "TaskFlow lab: security check passed (realm=${realmName}, authorization=${authName})."
