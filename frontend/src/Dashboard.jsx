import { useEffect, useMemo, useState } from "react";
import { AlertTriangle, Database, PlusCircle, Search, ShieldCheck, Sparkles } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Badge } from "./components/ui/badge";
import { Button } from "./components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle
} from "./components/ui/dialog";
import { Input } from "./components/ui/input";
import { Progress } from "./components/ui/progress";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./components/ui/table";
import { checkHealth, createAudit, fetchAudits, fetchStats } from "./lib/api";

const initialForm = {
  project_name: "",
  repo_url_or_path: "",
  tech_stack: "",
  project_description: ""
};

function statCards(stats) {
  return [
    {
      label: "Total Audits",
      value: stats.total_audits || 0,
      icon: Database
    },
    {
      label: "Average Security Score",
      value: stats.average_security_score || 0,
      icon: ShieldCheck
    },
    {
      label: "Pending Issues",
      value: stats.pending_issues || 0,
      icon: AlertTriangle
    }
  ];
}

function riskTone(audit) {
  return audit?.report_data?.metrics?.risk_level || audit.status;
}

export default function Dashboard() {
  const [audits, setAudits] = useState([]);
  const [stats, setStats] = useState({});
  const [health, setHealth] = useState("checking");
  const [search, setSearch] = useState("");
  const [open, setOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState(initialForm);
  const [error, setError] = useState("");

  const loadData = async () => {
    const [statsRes, auditsRes, healthRes] = await Promise.all([fetchStats(), fetchAudits(), checkHealth()]);
    setStats(statsRes);
    setAudits(auditsRes);
    setHealth(healthRes.database);
  };

  useEffect(() => {
    loadData().catch(() => {
      setHealth("disconnected");
    });
  }, []);

  const filteredAudits = useMemo(() => {
    const term = search.toLowerCase().trim();
    if (!term) return audits;
    return audits.filter((audit) => {
      return (
        audit.project_name.toLowerCase().includes(term) ||
        audit.repo_url_or_path.toLowerCase().includes(term) ||
        (audit.report_data?.summary || "").toLowerCase().includes(term)
      );
    });
  }, [audits, search]);

  const latestCompleted = useMemo(() => {
    return audits.find((audit) => audit.status === "completed" && audit.report_data?.breakdown?.length);
  }, [audits]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setError("");

    try {
      await createAudit({
        ...form,
        tech_stack: form.tech_stack
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean)
      });
      setForm(initialForm);
      setOpen(false);
      await loadData();
    } catch (submitError) {
      const message = submitError?.response?.data?.detail || "Could not create audit.";
      setError(String(message));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-7xl p-4 pb-10 md:p-8">
      <header className="mb-6 flex flex-col gap-4 md:mb-8 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight md:text-3xl">DevAudit Pro Dashboard</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            AI-powered project health reporting for freelance delivery teams.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Badge tone={health === "connected" ? "completed" : "failed"}>
            DB: {health === "connected" ? "Online" : "Offline"}
          </Badge>
          <Button onClick={() => setOpen(true)}>
            <PlusCircle className="mr-2 h-4 w-4" />
            Start New Audit
          </Button>
        </div>
      </header>

      <section className="grid gap-4 md:grid-cols-3">
        {statCards(stats).map((item) => (
          <Card key={item.label}>
            <CardContent className="pt-6">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">{item.label}</p>
                  <p className="mt-1 text-2xl font-bold">{item.value}</p>
                </div>
                <item.icon className="h-5 w-5 text-primary" />
              </div>
            </CardContent>
          </Card>
        ))}
      </section>

      <section className="mt-5 grid gap-5 lg:grid-cols-[1.4fr_1fr]">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-primary" />
              Audit List
            </CardTitle>
            <CardDescription>Search and review all previous project audits.</CardDescription>
            <div className="relative mt-2">
              <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                className="pl-9"
                placeholder="Search by project, repo, or summary"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Project</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Risk</TableHead>
                  <TableHead>Security</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredAudits.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={4} className="text-center text-muted-foreground">
                      No audits yet.
                    </TableCell>
                  </TableRow>
                )}
                {filteredAudits.map((audit) => (
                  <TableRow key={audit.id}>
                    <TableCell>
                      <p className="font-medium">{audit.project_name}</p>
                      <p className="text-xs text-muted-foreground">{audit.repo_url_or_path}</p>
                    </TableCell>
                    <TableCell>
                      <Badge tone={audit.status}>{audit.status}</Badge>
                    </TableCell>
                    <TableCell>
                      <Badge tone={riskTone(audit)}>{riskTone(audit)}</Badge>
                    </TableCell>
                    <TableCell>
                      <div className="min-w-28">
                        <Progress value={audit.report_data?.metrics?.security_score || 0} />
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Visual Report</CardTitle>
            <CardDescription>Latest completed audit scoring breakdown.</CardDescription>
          </CardHeader>
          <CardContent>
            {!latestCompleted && (
              <p className="text-sm text-muted-foreground">Run an audit to see charts and detailed health metrics.</p>
            )}
            {latestCompleted && (
              <div className="space-y-4">
                <p className="text-sm font-medium">{latestCompleted.project_name}</p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={latestCompleted.report_data.breakdown}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="name" fontSize={12} />
                      <YAxis domain={[0, 100]} fontSize={12} />
                      <Tooltip />
                      <Bar dataKey="score" fill="#0072e5" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </section>

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Start New Audit</DialogTitle>
            <DialogDescription>
              Submit project metadata and generate a structured health report.
            </DialogDescription>
          </DialogHeader>
          <form className="space-y-3" onSubmit={handleSubmit}>
            <Input
              placeholder="Project Name"
              value={form.project_name}
              onChange={(event) => setForm((prev) => ({ ...prev, project_name: event.target.value }))}
              required
            />
            <Input
              placeholder="Repo URL or Local Path"
              value={form.repo_url_or_path}
              onChange={(event) => setForm((prev) => ({ ...prev, repo_url_or_path: event.target.value }))}
              required
            />
            <Input
              placeholder="Tech Stack (comma separated)"
              value={form.tech_stack}
              onChange={(event) => setForm((prev) => ({ ...prev, tech_stack: event.target.value }))}
              required
            />
            <textarea
              className="min-h-28 w-full rounded-md border border-input bg-card px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              placeholder="Project Description"
              value={form.project_description}
              onChange={(event) => setForm((prev) => ({ ...prev, project_description: event.target.value }))}
              required
            />
            {error && <p className="text-sm text-danger">{error}</p>}
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" disabled={submitting}>
                {submitting ? "Running Audit..." : "Run Audit"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
