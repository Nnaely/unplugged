using Godot;

// Player Controller FPS (sistem bersama, bagian Nakata / Anggota 1).
// Gerak WASD, lari Shift, lompat Space.
public partial class PlayerController : CharacterBody3D
{
	[Export] public float WalkSpeed = 3.5f;
	[Export] public float SprintSpeed = 5.5f;
	[Export] public float JumpVelocity = 4.5f;

	private float _gravity;

	public override void _Ready()
	{
		_gravity = (float)ProjectSettings.GetSetting("physics/3d/default_gravity");
	}

	public override void _PhysicsProcess(double delta)
	{
		Vector3 velocity = Velocity;

		if (!IsOnFloor())
			velocity.Y -= _gravity * (float)delta;
		else if (Input.IsActionJustPressed("jump"))
			velocity.Y = JumpVelocity;

		Vector2 inputDir = Input.GetVector(
			"move_left", "move_right", "move_forward", "move_back");
		Vector3 direction = (Transform.Basis * new Vector3(inputDir.X, 0f, inputDir.Y)).Normalized();

		float speed = Input.IsActionPressed("sprint") ? SprintSpeed : WalkSpeed;
		if (direction != Vector3.Zero)
		{
			velocity.X = direction.X * speed;
			velocity.Z = direction.Z * speed;
		}
		else
		{
			velocity.X = Mathf.MoveToward(velocity.X, 0f, speed);
			velocity.Z = Mathf.MoveToward(velocity.Z, 0f, speed);
		}

		Velocity = velocity;
		MoveAndSlide();
	}
}
