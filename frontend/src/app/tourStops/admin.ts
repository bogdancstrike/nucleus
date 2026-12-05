/** Tours of the administration pages for who and what: the admin home, users, roles, groups, organisations, tags and system settings. */

import type { TourStop } from "@/app/tours";

export const adminTours: Record<string, TourStop[]> = {
  "/admin": [
    {
      title: "Everything that governs the platform",
      description:
        "Grouped by what it protects rather than alphabetically: who people are, what they may do, what the platform is doing, and what has been done. Nothing here is gated by a feature flag — an administrator could otherwise switch off their own way back.",
    },
    {
      target: "admin-map",
      title: "Only what your role can open",
      description:
        "A tile you cannot use is not shown greyed. Administration is exactly where a list of doors somebody cannot open teaches them the shape of a permission system they are not part of.",
    },
  ],

  "/admin/users": [
    {
      title: "People, and what they may do",
      description:
        "Identity comes from Keycloak; this is the platform's side of it — membership, role and standing. Editing somebody's role here changes what they may do at the next request rather than at their next sign-in.",
    },
    {
      target: "user-filters",
      title: "Filtered on the server",
      description:
        "Role and status are the two questions asked of this page — “who are the administrators” and “who is still active” — so they are controls rather than columns to sort by, and the count below reflects them.",
    },
    {
      target: "user-table",
      title: "A person is a record, not a row of switches",
      description:
        "Opening one shows their role, their groups, their sessions and their recent activity together, because deciding whether an account should still be active is a question you cannot answer from a status column.",
    },
  ],

  "/admin/roles": [
    {
      title: "What a role may do, as one page",
      description:
        "Permissions are the platform's own catalogue, so this screen cannot grant something nothing checks. Every page, every endpoint and every button reads the same list.",
    },
    {
      target: "custom-roles",
      title: "Built-in roles are shown, not edited",
      description:
        "Administrator, manager, member and viewer are what the seed, the tests and the documentation mean. A platform where the meaning of “viewer” is editable is a platform where no statement about viewers is true for long.",
    },
    {
      target: "new-role",
      title: "A role is copied, then narrowed",
      description:
        "Starting from an empty set of permissions produces a role somebody grants far too much to, because granting is what makes it work. Starting from the nearest existing role makes taking away the natural move.",
    },
  ],

  "/admin/groups": [
    {
      title: "Membership, separated from permission",
      description:
        "A group says who works together; a role says what they may do. Joining a team should not silently change what somebody may delete, which is what happens when the two are one concept.",
    },
    {
      target: "groups-table",
      title: "Groups are how sharing scales",
      description:
        "A dashboard shared with eleven people is eleven shares to revoke when somebody leaves. Shared with a group, it is one membership.",
    },
    {
      target: "group-grants",
      title: "Grants are additive, and shown as such",
      description:
        "A group can only ever add to what its members may do. A group that took permissions away would mean somebody's access depending on the order their groups were evaluated in.",
    },
  ],

  "/admin/organizations": [
    {
      title: "The shape of the organisation",
      description:
        "Departments, their people and who reports to whom. It is here rather than under users because the structure outlives any individual in it.",
    },
    {
      target: "org-tree",
      title: "Headcount is counted, not typed",
      description:
        "Each department's number is derived from the people actually in it. A typed headcount is a number that is wrong the first week and stays wrong.",
    },
    {
      target: "unplaced",
      title: "People with no department are named",
      description:
        "Rather than quietly excluded from every total. A tree whose numbers do not add up to the staff list is a tree somebody stops trusting.",
    },
  ],

  "/admin/tags": [
    {
      title: "The vocabulary people label records with",
      description:
        "Tags applied on records across every dataset are managed here as one list. Free-text labels produce four spellings of “urgent” within a month, and then nothing can be counted.",
    },
    {
      target: "tags-table",
      title: "Usage is on the tag",
      description:
        "How many records carry it, so an unused tag can be retired and a heavily used one is obviously not safe to rename casually.",
    },
    {
      target: "tags-categories",
      title: "Categories group the vocabulary",
      description:
        "A category is what makes a list of eighty tags navigable and what lets a record picker offer the right dozen first. It is also what gives a tag its colour, so colour stays meaningful.",
    },
  ],

  "/admin/settings": [
    {
      title: "The platform's own configuration",
      description:
        "Each setting carries its type, its allowed values and its default, so this screen renders a real control rather than a text box for everything. The declaration is the server's; this page only edits values.",
    },
    {
      target: "settings-categories",
      title: "Grouped by what they affect",
      description:
        "A flat list of sixty settings is one nobody finds anything in. The categories come from the declaration, which is also what keeps them in step as settings are added.",
    },
    {
      target: "settings-groups",
      title: "A changed value can be put back",
      description:
        "Every setting shows its default and offers a reset, so experimenting is reversible. A configuration screen with no way home is one people stop touching.",
    },
  ],
};
