import pulumi_aws as aws

def configure(asg, lb, target_group):
    aws.autoscaling.Schedule(
        "scale-up-morning",
        autoscaling_group_name=asg.name,
        desired_capacity=3,
        recurrence="0 8 * * *"
    )

    aws.autoscaling.Schedule(
        "scale-down-night",
        autoscaling_group_name=asg.name,
        desired_capacity=1,
        recurrence="0 20 * * *"
    )
