import pulumi_aws as aws

def configure(asg):
    # === 1. Políticas ===
    scale_up_policy = aws.autoscaling.Policy("custom-scale-up",
        adjustment_type="ChangeInCapacity",
        autoscaling_group_name=asg.name,
        scaling_adjustment=1
    )

    scale_down_policy = aws.autoscaling.Policy("custom-scale-down",
        adjustment_type="ChangeInCapacity",
        autoscaling_group_name=asg.name,
        scaling_adjustment=-1
    )

    # === 2. Métricas personalizadas ===
    aws.cloudwatch.MetricAlarm("custom-high",
        comparison_operator="GreaterThanThreshold",
        evaluation_periods=2,
        metric_name="ActiveUsers",
        namespace="MyApp",
        period=60,
        statistic="Average",
        threshold=100,  # Si hay más de 100 usuarios
        alarm_description="Escala hacia arriba si hay más de 100 usuarios activos",
        dimensions={"AutoScalingGroupName": asg.name},
        alarm_actions=[scale_up_policy.arn]
    )

    aws.cloudwatch.MetricAlarm("custom-low",
        comparison_operator="LessThanThreshold",
        evaluation_periods=2,
        metric_name="ActiveUsers",
        namespace="MyApp",
        period=60,
        statistic="Average",
        threshold=20,  # Si hay menos de 20 usuarios
        alarm_description="Reduce instancias si hay menos de 20 usuarios activos",
        dimensions={"AutoScalingGroupName": asg.name},
        alarm_actions=[scale_down_policy.arn]
    )
