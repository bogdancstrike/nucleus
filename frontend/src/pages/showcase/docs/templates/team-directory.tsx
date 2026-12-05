import { Button, Card, Col, Input, Row, Segmented, Tag } from "antd";
import { MailOutlined, MessageOutlined, SearchOutlined } from "@ant-design/icons";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";
import { PersonAvatar } from "@/components/PersonAvatar";
import { useUrlParam } from "@/framework";

const PEOPLE = [
  { name: "Ada Administrator", initials: "AA", title: "Platform lead", team: "Engineering", city: "Berlin", skills: ["Security", "SSO"] },
  { name: "Mara Manager", initials: "MM", title: "Sales manager", team: "Sales", city: "Berlin", skills: ["Enterprise", "German"] },
  { name: "Otto Operator", initials: "OO", title: "Support engineer", team: "Support", city: "Rotterdam", skills: ["Billing", "Dutch"] },
  { name: "Lars Holm", initials: "LH", title: "Logistics analyst", team: "Operations", city: "Lyon", skills: ["Carriers", "French"] },
  { name: "Ines Costa", initials: "IC", title: "Designer", team: "Engineering", city: "Lisbon", skills: ["Research", "Portuguese"] },
];
const TEAMS = ["All", "Engineering", "Sales", "Support", "Operations"];

export default function TeamDirectoryTemplate() {
  const [team, setTeam] = useUrlParam("team", { fallback: "All", allowed: TEAMS });
  const [term, setTerm] = useState("");
  const needle = term.toLowerCase();
  const shown = PEOPLE.filter((p) => (team === "All" || p.team === team) && (!needle || [p.name, p.title, ...p.skills].some((text) => text.toLowerCase().includes(needle))));
  return (
    <div className="nx-ad">
      <PageHeader title={<>Team <em>directory</em></>} subtitle={`${PEOPLE.length} people in ${TEAMS.length - 1} teams`} />
      <div className="nx-ad-bar" role="search">
        <Input className="nx-ad-grow" prefix={<SearchOutlined />} value={term} onChange={(event) => setTerm(event.target.value)} placeholder="Name, role or skill — try “French”" aria-label="Search people" />
        <Segmented aria-label="Team" value={team} onChange={(value) => setTeam(value)} options={TEAMS} />
      </div>
      <Row gutter={[14, 14]}>
        {shown.map((person) => (
          <Col key={person.name} xs={24} sm={12} xl={8}>
            <Card actions={[<Button key="mail" type="text" icon={<MailOutlined />}>Email</Button>, <Button key="chat" type="text" icon={<MessageOutlined />}>Message</Button>]}>
              <Card.Meta avatar={<PersonAvatar initials={person.initials} size={44} />} title={person.name} description={`${person.title} · ${person.team} · ${person.city}`} />
              <div>{person.skills.map((skill) => <Tag key={skill} bordered={false}>{skill}</Tag>)}</div>
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  );
}
