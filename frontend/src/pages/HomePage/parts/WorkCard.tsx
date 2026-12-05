import { Card, Skeleton, Space, Tag, Typography } from "antd";
import { Link } from "react-router-dom";
import { relativeTime } from "@/lib/time";
import { EmptyState, PermissionRequired, QueryBoundary } from "@/framework";

const { Text } = Typography;

import type { HomePageData } from "../useHomePage";

/** The reader's assigned tasks, soonest due first. */
export function WorkCard({ page }: { page: HomePageData }) {
  const { tasks } = page;
  return (
    <PermissionRequired permissions="tasks.view">
        <Card
          size="small"
          title="Your work"
          data-testid="home-tasks"
          extra={
            <Link to="/tasks" className="nu-quiet-link">
              The queue
            </Link>
          }
        >
          <QueryBoundary
            query={tasks}
            loading={<Skeleton active paragraph={{ rows: 3 }} />}
            empty={<EmptyState compact title="Nothing is assigned to you" />}
          >
            {(data) => (
            <div className="nx-ov-rows">
              {data.items.map((row) => (
                <div key={String(row["id"])} className="nu-home-task">
                  <Link to={`/tasks/${String(row["id"])}`} className="nu-home-task-title">
                    {String(row["title"])}
                  </Link>
                  <Space size={4}>
                    <Tag bordered={false}>{String(row["status"]).toLowerCase()}</Tag>
                    {typeof row["due_date"] === "string" && (
                      <Text
                        type={
                          new Date(row["due_date"]).valueOf() < Date.now() ? "danger" : "secondary"
                        }
                      >
                        {relativeTime(row["due_date"])}
                      </Text>
                    )}
                  </Space>
                </div>
              ))}
            </div>
            )}
          </QueryBoundary>
        </Card>
    </PermissionRequired>
  );
}
