# 🤝 Guide de Contribution

Merci de votre intérêt pour contribuer à TikTok OSINT ! Ce guide vous aidera à soumettre vos contributions.

## 📋 Table des Matières

- [Code de Conduite](#code-de-conduite)
- [Comment Contribuer](#comment-contribuer)
- [Signaler un Bug](#signaler-un-bug)
- [Proposer une Fonctionnalité](#proposer-une-fonctionnalité)
- [Soumettre une Pull Request](#soumettre-une-pull-request)
- [Standards de Code](#standards-de-code)
- [Structure des Commits](#structure-des-commits)
- [Tests](#tests)
- [Documentation](#documentation)

## 📜 Code de Conduite

### Notre Engagement

Nous nous engageons à faire de la participation à ce projet une expérience sans harcèlement pour tous, indépendamment de l'âge, la taille corporelle, le handicap visible ou invisible, l'ethnicité, les caractéristiques sexuelles, l'identité et l'expression de genre, le niveau d'expérience, l'éducation, le statut socio-économique, la nationalité, l'apparence personnelle, la race, la religion ou l'identité et l'orientation sexuelles.

### Nos Standards

Exemples de comportements qui contribuent à créer un environnement positif :

- ✅ Utiliser un langage accueillant et inclusif
- ✅ Respecter les différents points de vue et expériences
- ✅ Accepter gracieusement les critiques constructives
- ✅ Se concentrer sur ce qui est le mieux pour la communauté
- ✅ Faire preuve d'empathie envers les autres membres

Exemples de comportements inacceptables :

- ❌ Langage ou imagerie sexualisés, attention sexuelle non désirée
- ❌ Trolling, commentaires insultants ou dérogatoires, attaques personnelles
- ❌ Harcèlement public ou privé
- ❌ Publication d'informations privées sans permission explicite
- ❌ Autre conduite inappropriée dans un cadre professionnel

## 🚀 Comment Contribuer

### Types de Contributions

Nous acceptons plusieurs types de contributions :

1. **Code** : Nouvelles fonctionnalités, corrections de bugs, optimisations
2. **Documentation** : Amélioration du README, guides, tutoriels
3. **Tests** : Tests unitaires, tests d'intégration, tests e2e
4. **Design** : Améliorations UX/UI, maquettes, icônes
5. **Traductions** : Traduction de l'interface et de la documentation
6. **Feedback** : Rapports de bugs, suggestions d'améliorations

### Workflow de Contribution

1. **Fork** le repository
2. **Clone** votre fork localement
3. **Créez** une branche pour votre contribution
4. **Développez** votre fonctionnalité ou correction
5. **Testez** vos changements localement
6. **Committez** avec des messages clairs
7. **Push** vers votre fork
8. **Ouvrez** une Pull Request

## 🐛 Signaler un Bug

### Avant de Signaler

- ✅ Vérifiez que le bug n'a pas déjà été signalé dans les [Issues](https://github.com/Ch4rC0M1n0U/TikTokRevenge/issues)
- ✅ Testez avec la dernière version du code
- ✅ Collectez les informations nécessaires pour reproduire le bug

### Template de Bug Report

```markdown
**Description du bug**
Description claire et concise du problème.

**Comment Reproduire**

1. Aller à '...'
2. Cliquer sur '...'
3. Scroller jusqu'à '...'
4. Voir l'erreur

**Comportement Attendu**
Description claire de ce qui devrait se passer.

**Screenshots**
Si applicable, ajoutez des screenshots.

**Environnement:**

- OS: [e.g. Ubuntu 24.04]
- Docker Version: [e.g. 24.0.5]
- Browser: [e.g. Chrome 120]
- Version: [e.g. 1.0.0]

**Logs**
```

Collez ici les logs pertinents

```

**Contexte Additionnel**
Tout autre contexte utile.
```

## ✨ Proposer une Fonctionnalité

### Avant de Proposer

- ✅ Vérifiez la [roadmap](TODO.md) et les issues existantes
- ✅ Assurez-vous que la fonctionnalité est dans le scope du projet
- ✅ Préparez une description détaillée avec cas d'usage

### Template de Feature Request

```markdown
**Problème Résolu**
Description claire du problème que cette fonctionnalité résoudrait.
Ex: "Je suis toujours frustré quand [...]"

**Solution Proposée**
Description claire de ce que vous voulez qu'il se passe.

**Alternatives Considérées**
Description des solutions ou fonctionnalités alternatives considérées.

**Mockups/Exemples**
Si applicable, ajoutez des mockups ou liens vers des exemples similaires.

**Contexte Additionnel**
Tout autre contexte ou screenshots.
```

## 🔧 Soumettre une Pull Request

### Checklist Avant Soumission

- [ ] Mon code suit le style du projet
- [ ] J'ai effectué une auto-review de mon code
- [ ] J'ai commenté le code dans les parties complexes
- [ ] J'ai mis à jour la documentation si nécessaire
- [ ] Mes changements ne génèrent pas de nouveaux warnings
- [ ] J'ai ajouté des tests qui prouvent que mon fix/feature fonctionne
- [ ] Les tests unitaires passent localement
- [ ] Les tests d'intégration passent
- [ ] J'ai vérifié qu'il n'y a pas de conflits avec main

### Structure d'une PR

**Titre**: Court et descriptif (max 50 caractères)

```
feat: ajouter export CSV
fix: corriger reconnexion WebSocket
docs: améliorer guide d'installation
```

**Description**:

```markdown
## Description

Description claire des changements.

## Type de changement

- [ ] Bug fix (changement non-breaking qui corrige un problème)
- [ ] Nouvelle fonctionnalité (changement non-breaking qui ajoute une fonctionnalité)
- [ ] Breaking change (fix ou feature qui modifie le comportement existant)
- [ ] Documentation

## Comment tester

1. Étape 1
2. Étape 2
3. Vérifier que X se produit

## Screenshots (si applicable)

![Description](url)

## Checklist

- [ ] Mon code suit le style du projet
- [ ] Tests passent localement
- [ ] Documentation mise à jour
- [ ] Pas de warnings générés
```

### Review Process

1. Un mainteneur review votre PR
2. Des changements peuvent être demandés
3. Effectuez les modifications demandées
4. La PR est mergée une fois approuvée

## 📝 Standards de Code

### Python (Backend)

```python
# Formatting: Black avec line-length=100
# Imports: isort
# Linting: Ruff ou Flake8
# Type hints: mypy

# Exemple de fonction documentée
def process_message(message: ChatMessage, session: LiveSession) -> bool:
    """
    Traite un message de chat et l'enregistre.

    Args:
        message: Message à traiter
        session: Session live associée

    Returns:
        True si le message a été traité avec succès

    Raises:
        ValueError: Si le message est invalide
    """
    if not message.content:
        raise ValueError("Message vide")

    # Logique de traitement
    return True
```

**Conventions:**

- Variables: `snake_case`
- Classes: `PascalCase`
- Constantes: `UPPER_CASE`
- Fonctions privées: `_leading_underscore`
- Docstrings: Google style

### JavaScript/Vue (Frontend)

```javascript
// Formatting: Prettier avec semi=false, singleQuote=true
// Linting: ESLint avec règles Vue.js

/**
 * Charge les sessions depuis l'API
 * @param {Object} filters - Filtres de recherche
 * @returns {Promise<Array>} Liste des sessions
 */
async function loadSessions(filters = {}) {
  try {
    const response = await livesAPI.listSessions(filters)
    return response.data
  } catch (error) {
    console.error('Erreur:', error)
    throw error
  }
}

// Composant Vue
<script setup>
import { ref, onMounted } from 'vue'

// Props
const props = defineProps({
  sessionId: {
    type: Number,
    required: true
  }
})

// État réactif
const loading = ref(false)
const messages = ref([])

// Méthodes
const loadMessages = async () => {
  loading.value = true
  try {
    // ...
  } finally {
    loading.value = false
  }
}

onMounted(loadMessages)
</script>
```

**Conventions:**

- Variables: `camelCase`
- Composants: `PascalCase`
- Constantes: `UPPER_CASE`
- Props: Toujours typées
- Événements: `kebab-case`

### SQL

```sql
-- Noms de tables: snake_case, pluriel
CREATE TABLE live_sessions (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES tiktok_accounts(id),
    started_at TIMESTAMP WITH TIME ZONE NOT NULL,
    -- Index pour performances
    INDEX idx_account_started (account_id, started_at)
);

-- Requêtes: indentation claire, majuscules pour mots-clés
SELECT
    s.id,
    s.title,
    COUNT(m.id) as message_count
FROM live_sessions s
LEFT JOIN chat_messages m ON m.live_session_id = s.id
WHERE s.started_at >= NOW() - INTERVAL '7 days'
GROUP BY s.id, s.title
ORDER BY s.started_at DESC;
```

## 📦 Structure des Commits

Nous suivons la convention [Conventional Commits](https://www.conventionalcommits.org/).

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: Nouvelle fonctionnalité
- `fix`: Correction de bug
- `docs`: Documentation uniquement
- `style`: Changements qui n'affectent pas le code (espaces, formatting)
- `refactor`: Refactoring sans changer le comportement
- `perf`: Amélioration de performance
- `test`: Ajout ou correction de tests
- `chore`: Changements du processus de build ou outils auxiliaires
- `ci`: Changements des fichiers de CI
- `revert`: Revert d'un commit précédent

### Scopes

- `backend`: Backend Python/FastAPI
- `frontend`: Frontend Vue.js
- `db`: Base de données
- `docker`: Configuration Docker
- `docs`: Documentation
- `api`: API endpoints

### Exemples

```bash
# Bonne pratique
git commit -m "feat(backend): ajouter endpoint pour statistiques utilisateur"
git commit -m "fix(frontend): corriger reconnexion WebSocket après timeout"
git commit -m "docs: mettre à jour guide d'installation"
git commit -m "refactor(db): optimiser requêtes de recherche avec index"

# Mauvaise pratique (éviter)
git commit -m "update"
git commit -m "fix bug"
git commit -m "changes"
```

## 🧪 Tests

### Backend Tests (pytest)

```python
# tests/test_tiktok_monitor.py
import pytest
from app.services.tiktok_monitor import TikTokMonitor

@pytest.fixture
async def monitor(db_session):
    return TikTokMonitor("test_user", db_session)

async def test_monitor_start(monitor):
    """Test que le moniteur démarre correctement"""
    await monitor.start()
    assert monitor.is_running is True

async def test_on_message(monitor, sample_message):
    """Test du traitement d'un message"""
    await monitor.on_comment(sample_message)
    assert len(monitor.message_buffer) == 1
```

### Frontend Tests (Vitest)

```javascript
// tests/Dashboard.spec.js
import { mount } from "@vue/test-utils";
import { describe, it, expect } from "vitest";
import Dashboard from "@/views/Dashboard.vue";

describe("Dashboard", () => {
  it("affiche les statistiques", () => {
    const wrapper = mount(Dashboard);
    expect(wrapper.find(".stats").exists()).toBe(true);
  });

  it("charge les comptes au montage", async () => {
    const wrapper = mount(Dashboard);
    await wrapper.vm.$nextTick();
    expect(wrapper.vm.accounts.length).toBeGreaterThan(0);
  });
});
```

### Lancer les Tests

```bash
# Backend
cd backend
pytest tests/ -v

# Frontend
cd frontend
npm run test

# Coverage
pytest --cov=app tests/
npm run test:coverage
```

## 📚 Documentation

### Code Comments

```python
# ✅ Bon: Explique le "pourquoi"
# On flush le buffer toutes les 50 messages pour éviter
# la surcharge mémoire et optimiser les écritures DB
if len(self.message_buffer) >= 50:
    await self.flush_buffer()

# ❌ Mauvais: Explique le "quoi" (évident)
# Vérifie si le buffer contient 50 messages
if len(self.message_buffer) >= 50:
    await self.flush_buffer()
```

### Docstrings

```python
class TikTokMonitor:
    """
    Moniteur pour un compte TikTok spécifique.

    Gère la connexion au live, la capture des messages et événements,
    et le stockage dans la base de données.

    Attributes:
        username: Nom d'utilisateur TikTok surveillé
        client: Client TikTokLive
        is_running: État du moniteur
        message_buffer: Buffer des messages en attente

    Example:
        >>> monitor = TikTokMonitor("khaby.lame", db_session)
        >>> await monitor.start()
        >>> # Le moniteur capture automatiquement les messages
    """
```

### README Updates

Quand vous ajoutez une fonctionnalité majeure:

- Mettez à jour le README.md
- Ajoutez des exemples d'utilisation
- Documentez les nouveaux endpoints API
- Mettez à jour les screenshots si nécessaire

## 🎯 Processus de Release

1. Mettre à jour CHANGELOG.md
2. Bump la version dans les fichiers appropriés
3. Créer un tag git: `git tag v1.1.0`
4. Pousser le tag: `git push origin v1.1.0`
5. Créer une release GitHub avec notes de version
6. Mettre à jour la documentation

## ❓ Questions?

- 💬 [Discussions GitHub](https://github.com/Ch4rC0M1n0U/TikTokRevenge/discussions)
- 🐛 [Issues](https://github.com/Ch4rC0M1n0U/TikTokRevenge/issues)
- 📧 Email: (si disponible)

## 🙏 Remerciements

Merci à tous les contributeurs qui aident à améliorer TikTok OSINT !

---

**En contribuant à ce projet, vous acceptez de respecter ces guidelines.**

Dernière mise à jour: Janvier 2026
