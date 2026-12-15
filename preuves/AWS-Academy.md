# Déploiement AWS Academy du 15 décembre 2026

Extraits de la console CloudShell en us-east-1, rôle voclabs. Le montant affiché avant déploiement était de 0 USD consommés sur 40 USD. La consommation finale reste à vérifier.

    Plan: 19 to add, 0 to change, 0 to destroy.
    Apply complete! Resources: 19 added, 0 changed, 0 destroyed.

Contrôles AWS CLI filtrés sur le projet, puis sur le volume predictedu-mysql

    EC2    t3.small running
    EC2    t3.small running
    EC2    t3.small running
    SSM    Online Online Online
    EBS    in-use 10 True

Seconde exécution de terraform plan -detailed-exitcode, code 0

    No changes. Your infrastructure matches the configuration.

Le volume chiffré est attaché. Le montage et la persistance MySQL restent à démontrer. K3s et l’application ne sont pas encore déployés sur ces machines.

Le répertoire CloudShell ~/pfa22/terraform contient les journaux plan.log, apply.log et verify.log ainsi que l’état privé. Ne jamais exporter cet état dans Git ou le ZIP. Depuis la même session CloudShell, après sauvegarde externe vérifiée et autorisation de destruction, utiliser terraform -chdir="$HOME/pfa22/terraform" destroy. Le Sandbox annonce une suppression automatique à expiration.
