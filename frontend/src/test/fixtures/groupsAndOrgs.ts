/** Groups and organisations, departments and teams. */


/**
 * Groups (§11).
 *
 * The fixture models the *two privileges* rather than one, because that is the
 * whole shape of the page: `groupsCanMembers` and `groupsCanGrants` are set
 * independently, and the grants handler refuses when the second is off — so a
 * page that drew the grants editor for a manager fails here rather than only
 * against the real server.
 */
export const groupRows: Record<string, unknown>[] = [];

export const GROUP_KINDS = ["TEAM", "OPERATIONAL", "GOVERNANCE", "BUSINESS"] as const;

export function group(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    description: null,
    kind: "TEAM",
    color: "#0891b2",
    permissions: [],
    member_count: 0,
    created_at: "2026-08-01T09:00:00Z",
    updated_at: "2026-09-01T09:00:00Z",
    ...overrides,
  };
}

export function seedGroups(): void {
  groupRows.length = 0;
  groupRows.push(
    group({
      id: "grp-oncall", name: "On-call", slug: "on-call", kind: "OPERATIONAL",
      description: "Who to page when a release goes wrong.",
      permissions: ["health.view", "jobs.manage", "logs.view"],
      member_count: 3,
    }),
    // Four grants, so the row has to start counting the overflow.
    group({
      id: "grp-stewards", name: "Data stewards", slug: "data-stewards", kind: "GOVERNANCE",
      permissions: ["audit.view", "records.export", "records.import", "logs.view"],
      member_count: 2,
    }),
    // Grants nothing and has nobody: the two "empty" cases the page must draw
    // as facts rather than as prompts.
    group({
      id: "grp-buddies", name: "Onboarding buddies", slug: "onboarding-buddies",
      permissions: [], member_count: 0,
    }),
  );
}

seedGroups();

export function resetGroups(): void {
  seedGroups();
  groupsCanMembers = true;
  groupsCanGrants = true;
}

/** The two privileges, flipped independently by a test. */
export let groupsCanMembers = true;

export let groupsCanGrants = true;

export function setGroupPrivileges(members: boolean, grants: boolean): void {
  groupsCanMembers = members;
  groupsCanGrants = grants;
}

export const GROUP_MEMBERS: Record<string, Array<Record<string, unknown>>> = {
  "grp-oncall": [
    {
      id: "usr-1", full_name: "Ada Administrator", initials: "AA",
      email: "ada@nucleus.local", username: "admin", avatar_url: null,
      status: "ACTIVE", role_code: "ADMINISTRATOR", job_title: "Head of Platform",
    },
    {
      id: "usr-2", full_name: "Otto Operator", initials: "OO",
      email: "otto@nucleus.local", username: "operator", avatar_url: null,
      status: "ACTIVE", role_code: "OPERATOR", job_title: "Site Reliability Engineer",
    },
  ],
  "grp-stewards": [
    {
      id: "usr-3", full_name: "Ana Analyst", initials: "AA",
      email: "ana@nucleus.local", username: "analyst", avatar_url: null,
      status: "ACTIVE", role_code: "ANALYST", job_title: "Data Analyst",
    },
  ],
  "grp-buddies": [],
};

/**
 * Organizations, departments and teams (§42).
 *
 * The fixture is a *tree*, three levels deep, with the two cases the page has
 * to draw honestly: a parent whose own people differ from its subtree's, and
 * an organisation with people and a team in no department at all — which is
 * the reason a tree can sum to less than the tenant's total.
 *
 * `headcount` is deliberately absent: the server counts `users.department_id`
 * and that column said 116 for a department with nobody in it.
 */
export const orgRows: Record<string, unknown>[] = [];

export function organization(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    legal_name: null,
    industry: "Logistics",
    tier: "STANDARD",
    status: "ACTIVE",
    logo_url: null,
    website: null,
    email: null,
    phone: null,
    address_line: null,
    city: "Rotterdam",
    country: "Netherlands",
    employee_count: 4200,
    people: 0,
    department_count: 0,
    team_count: 0,
    created_at: "2026-01-04T09:00:00Z",
    updated_at: "2026-09-01T09:00:00Z",
    ...overrides,
  };
}

export function seedOrgs(): void {
  orgRows.length = 0;
  orgRows.push(
    organization({
      id: "org-northwind", name: "Northwind Group", slug: "northwind-group",
      tier: "ENTERPRISE", people: 12, department_count: 4, team_count: 3,
    }),
    organization({
      id: "org-contoso", name: "Contoso Systems", slug: "contoso-systems",
      tier: "STARTER", people: 2, department_count: 0, team_count: 0,
      city: "Lisbon", country: "Portugal", employee_count: 40,
    }),
  );
}

seedOrgs();

export function resetOrgs(): void {
  seedOrgs();
  orgsCanManage = true;
}

export let orgsCanManage = true;

export function setOrgsCanManage(value: boolean): void {
  orgsCanManage = value;
}

export const ORG_LEAD = {
  id: "usr-lead", full_name: "Mara Manager", initials: "MM",
  avatar_url: null, job_title: "Engineering Manager",
};

/** Three levels, so the depth limit and the rollup are both observable. */
export const ORG_TREES: Record<string, Record<string, unknown>> = {
  "org-northwind": {
    departments: [
      {
        id: "dep-eng", name: "Engineering", code: "ENG", description: null,
        cost_center: "CC-ENG-100", parent_id: null, manager: ORG_LEAD, depth: 0,
        // Its own two, and seven counting everything below — the pair the page
        // must not collapse into one number.
        people: 2, people_in_subtree: 7,
        teams: [
          { id: "tm-atlas", name: "Atlas", slug: "atlas", description: null, color: "#5b5bd6", lead: ORG_LEAD },
        ],
        children: [
          {
            id: "dep-plt", name: "Engineering — Platform", code: "ENG-PLT",
            description: null, cost_center: null, parent_id: "dep-eng",
            manager: null, depth: 1, people: 3, people_in_subtree: 5, teams: [],
            children: [
              {
                id: "dep-plt-core", name: "Platform — Core", code: "ENG-PLT-COR",
                description: null, cost_center: null, parent_id: "dep-plt",
                manager: null, depth: 2, people: 2, people_in_subtree: 2,
                teams: [], children: [],
              },
            ],
          },
        ],
      },
      {
        id: "dep-sales", name: "Sales", code: "SLS", description: null,
        cost_center: null, parent_id: null, manager: null, depth: 0,
        people: 4, people_in_subtree: 4, teams: [], children: [],
      },
      // Nothing in it at all: the branch where retiring changes nothing else,
      // and the state a just-created department is in.
      {
        id: "dep-legacy", name: "Legacy", code: "LGC", description: null,
        cost_center: null, parent_id: null, manager: null, depth: 0,
        people: 0, people_in_subtree: 0, teams: [], children: [],
      },
    ],
    // The reason this tenant's tree sums to 11 while it holds 12 accounts.
    unplaced_teams: [
      { id: "tm-floating", name: "Wayfinder", slug: "wayfinder", description: null, color: "#0891b2", lead: null },
    ],
    depth: 2,
    unassigned_people: 1,
  },
  "org-contoso": {
    departments: [],
    unplaced_teams: [],
    depth: 0,
    unassigned_people: 2,
  },
};
