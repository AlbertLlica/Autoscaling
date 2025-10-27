import pulumi_aws as aws

def configure(asg):
    # === 1. Crear políticas de escalado ===
    scale_up_policy = aws.autoscaling.Policy("scale-up",
        adjustment_type="ChangeInCapacity",
        autoscaling_group_name=asg.name,
        scaling_adjustment=1
    )

    scale_down_policy = aws.autoscaling.Policy("scale-down",
        adjustment_type="ChangeInCapacity",
        autoscaling_group_name=asg.name,
        scaling_adjustment=-1
    )

    # === 2. Crear alarmas de CPU directamente con sus acciones ===
    cpu_alarm_high = aws.cloudwatch.MetricAlarm("cpu-alarm-high",
        comparison_operator="GreaterThanThreshold",
        evaluation_periods=2,
        metric_name="CPUUtilization",
        namespace="AWS/EC2",
        period=60,
        statistic="Average",
        threshold=70,
        alarm_description="Aumenta instancias si CPU > 70%",
        dimensions={"AutoScalingGroupName": asg.name},
        alarm_actions=[scale_up_policy.arn],   # se referencia directamente
    )

    cpu_alarm_low = aws.cloudwatch.MetricAlarm("cpu-alarm-low",
        comparison_operator="LessThanThreshold",
        evaluation_periods=2,
        metric_name="CPUUtilization",
        namespace="AWS/EC2",
        period=60,
        statistic="Average",
        threshold=20,
        alarm_description="Reduce instancias si CPU < 20%",
        dimensions={"AutoScalingGroupName": asg.name},
        alarm_actions=[scale_down_policy.arn], # se referencia directamente
    )

    return {
        "scale_up_policy": scale_up_policy,
        "scale_down_policy": scale_down_policy,
        "cpu_alarm_high": cpu_alarm_high,
        "cpu_alarm_low": cpu_alarm_low
    }
