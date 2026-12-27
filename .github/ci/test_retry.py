import unittest
from unittest.mock import Mock

from retry_runner import NO_RUNNER, current, retry_path


class Recovery(unittest.TestCase):
    def setUp(self):
        self.run = dict(path=".github/workflows/ci.yml", run_attempt=1, id=15,
                        status="completed", conclusion="failure", event="push",
                        head_repository={"full_name":"org/repo"}, head_branch="master", head_sha="a")
        self.job = dict(id=7, conclusion="cancelled", steps=[], runner_name="", runner_id=0)
        self.notes = [dict(message=NO_RUNNER, annotation_level="failure")]
        self.jobs = [dict(conclusion="success"), self.job]

    def get(self, path):
        if path == "branches/master":
            return {"commit": {"sha":"a"}}
        if path.startswith("check-runs/"):
            return self.notes
        if path.startswith("pulls/"):
            return {"state":"open", "head":{"sha":"a"}}
        self.assertEqual(path, "actions/runs/15/attempts/1/jobs?per_page=100")
        return {"total_count": len(self.jobs), "jobs": self.jobs}

    def test_target(self):
        self.assertTrue(current(self.run, "org/repo", self.get))
        self.assertEqual(retry_path(self.run,self.get), "actions/jobs/7/rerun")
        self.jobs.append(dict(self.job,id=8))
        self.assertEqual(retry_path(self.run,self.get), "actions/runs/15/rerun-failed-jobs")
        self.jobs.append(dict(conclusion="failure",steps=[{"name":"test"}]))
        self.assertIsNone(retry_path(self.run,self.get))

    def test_do_not_retry(self):
        for changes in (dict(run_attempt=2),dict(head_sha="old"),dict(head_repository=None),
                        dict(conclusion="cancelled"),dict(head_branch="v0.1.0"),
                        dict(path=".github/workflows/release.yaml")):
            self.assertFalse(current(dict(self.run,**changes),"org/repo",self.get))
        for changes in (dict(steps=[{}]),dict(runner_name="runner"),dict(labels=["self-hosted"])):
            self.jobs=[dict(self.job,**changes)]
            self.assertIsNone(retry_path(self.run,self.get))
        self.jobs=[self.job]
        self.notes[0]["message"]="tests failed"
        self.assertIsNone(retry_path(self.run,self.get))
        self.assertIsNone(retry_path(self.run,Mock(return_value={"jobs":[],"total_count":200})))

    def test_same_repository_pr(self):
        pr=dict(self.run,event="pull_request",pull_requests=[{"number":1}])
        self.assertTrue(current(pr,"org/repo",self.get))
        self.assertFalse(current(pr,"other/repo",self.get))
