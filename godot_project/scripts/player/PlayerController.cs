using Godot;

// Player Controller FPS (sistem bersama, bagian Nakata / Anggota 1).
// Gerak WASD, lari Shift, lompat Space, mouse look (pitch -80 s.d. 80 derajat),
// senter toggle F, Esc pause sederhana + lepas mouse.
// Interaksi E dan HUD dikerjakan di potong berikutnya, belum di sini.
public partial class PlayerController : CharacterBody3D
{
	[Export] public float WalkSpeed = 3.5f;
	[Export] public float SprintSpeed = 5.5f;
	[Export] public float JumpVelocity = 4.5f;
	[Export] public float MouseSensitivity = 0.002f;

	// Grup permukaan lantai yang sedang diinjak (surface_wood/stone/metal),
	// buat suara langkah di sistem audio nanti. Kosong kalau tidak di lantai.
	public string CurrentSurface { get; private set; } = "";

	private Node3D _head;
	private SpotLight3D _flashlight;
	private Label _pauseLabel;
	private float _pitch;
	private bool _paused;
	private float _gravity;

	public override void _Ready()
	{
		_head = GetNode<Node3D>("Head");
		_flashlight = GetNode<SpotLight3D>("Head/Camera3D/Flashlight");
		_pauseLabel = GetNode<Label>("PauseLayer/PauseLabel");
		_gravity = (float)ProjectSettings.GetSetting("physics/3d/default_gravity");
		Input.MouseMode = Input.MouseModeEnum.Captured;
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (@event.IsActionPressed("pause"))
		{
			_paused = !_paused;
			_pauseLabel.Visible = _paused;
			Input.MouseMode = _paused
				? Input.MouseModeEnum.Visible
				: Input.MouseModeEnum.Captured;
			return;
		}

		if (_paused)
			return;

		// Klik buat nangkap mouse lagi kalau sempat lepas.
		if (@event is InputEventMouseButton click && click.Pressed
			&& Input.MouseMode != Input.MouseModeEnum.Captured)
		{
			Input.MouseMode = Input.MouseModeEnum.Captured;
			return;
		}

		if (@event is InputEventMouseMotion motion
			&& Input.MouseMode == Input.MouseModeEnum.Captured)
		{
			RotateY(-motion.Relative.X * MouseSensitivity);
			_pitch = Mathf.Clamp(
				_pitch - motion.Relative.Y * MouseSensitivity,
				Mathf.DegToRad(-80f), Mathf.DegToRad(80f));
			_head.Rotation = new Vector3(_pitch, 0f, 0f);
		}

		if (@event.IsActionPressed("flashlight"))
			_flashlight.Visible = !_flashlight.Visible;
	}

	public override void _PhysicsProcess(double delta)
	{
		if (_paused)
			return;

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
		UpdateCurrentSurface();
	}

	private void UpdateCurrentSurface()
	{
		CurrentSurface = "";
		if (!IsOnFloor())
			return;

		for (int i = 0; i < GetSlideCollisionCount(); i++)
		{
			if (GetSlideCollision(i).GetCollider() is Node collider)
			{
				foreach (string group in new[] { "surface_wood", "surface_stone", "surface_metal" })
				{
					if (collider.IsInGroup(group))
					{
						CurrentSurface = group;
						return;
					}
				}
			}
		}
	}
}
