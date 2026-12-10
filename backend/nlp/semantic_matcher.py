
try:
    from sentence_transformers import SentenceTransformer, util
    SEMANTIC_AVAILABLE = True

except (ImportError, OSError):
    SentenceTransformer = None
    util = None
    SEMANTIC_AVAILABLE = False


class SemanticSkillMatcher:

    def __init__(self):
        self.model = None

        if SEMANTIC_AVAILABLE:
            try:
                self.model = SentenceTransformer("all-MiniLM-L6-v2")
            except (ImportError, OSError, RuntimeError):
                self.model = None

    def similarity(self, skill1, skill2):

        if self.model is None:
            return 0.0

        embeddings = self.model.encode(
            [skill1, skill2],
            convert_to_tensor=True
        )

        score = util.cos_sim(
            embeddings[0],
            embeddings[1]
        )

        return float(score.item())

    def analyze_skills(
        self,
        candidate_skills,
        required_skills,
        semantic_threshold=0.65
    ):

        exact_matches = []
        semantic_relations = []
        unmatched_skills = []

        candidate_lookup = {
            skill.lower(): skill
            for skill in candidate_skills
        }

        for required in required_skills:

            matched_skill = candidate_lookup.get(required.lower())

            if matched_skill:
                exact_matches.append({
                    "required_skill": required,
                    "matched_skill": matched_skill,
                    "similarity": 1.0
                })
                continue

            best_candidate = None
            best_score = 0.0

            if self.model is not None:

                for candidate in candidate_skills:

                    score = self.similarity(candidate, required)

                    if score > best_score:
                        best_score = score
                        best_candidate = candidate

            if best_score >= semantic_threshold:

                semantic_relations.append({
                    "required_skill": required,
                    "related_skill": best_candidate,
                    "similarity": round(best_score, 3)
                })

            else:

                unmatched_skills.append({
                    "required_skill": required,
                    "best_candidate": best_candidate,
                    "similarity": round(best_score, 3)
                })

        return {
            "exact_matches": exact_matches,
            "semantic_relations": semantic_relations,
            "unmatched_skills": unmatched_skills
        }

    def match_skills(
        self,
        candidate_skills,
        required_skills,
        threshold=0.55
    ):

        matches = []

        for candidate in candidate_skills:

            for required in required_skills:

                if candidate.lower() == required.lower():

                    matches.append({
                        "candidate_skill": candidate,
                        "required_skill": required,
                        "similarity": 1.0
                    })

                elif self.model is not None:

                    score = self.similarity(candidate, required)

                    if score >= threshold:

                        matches.append({
                            "candidate_skill": candidate,
                            "required_skill": required,
                            "similarity": round(score, 3)
                        })

        return matches


if __name__ == "__main__":

    matcher = SemanticSkillMatcher()

    candidate_skills = ["Python", "PyTorch", "SQL"]

    required_skills = [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "SQL"
    ]

    print("Semantic matching available:", matcher.model is not None)

    result = matcher.analyze_skills(
        candidate_skills,
        required_skills
    )

    print(result)
