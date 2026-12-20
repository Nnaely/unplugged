using Godot;

/// <summary>
/// Sistem deteksi interaksi menggunakan RayCast3D dari kamera pemain.
/// Pasang skrip ini pada node RayCast3D di bawah Camera3D.
/// </summary>
public partial class InteractionSystem : RayCast3D
{
    [Export] public float InteractionDistance { get; set; } = 3.0f;
    [Export] public Node3D PlayerNode { get; set; }
    [Export] public HudController Hud { get; set; }

    private IInteractable _currentTarget;

    public override void _Ready()
    {
        Enabled = true;
        TargetPosition = new Vector3(0.0f, 0.0f, -InteractionDistance);

        if (PlayerNode == null)
        {
            PlayerNode = GetOwner<Node3D>();
        }
    }

    public override void _Process(double delta)
    {
        UpdateTarget();

        if (_currentTarget != null && IsInteractPressed())
        {
            _currentTarget.Interact(PlayerNode);
            // Segarkan teks prompt kalau status objek langsung berubah (mis. lentera on/off)
            UpdatePromptText();
        }
    }

    private void UpdateTarget()
    {
        _currentTarget = null;

        if (IsColliding())
        {
            GodotObject collider = GetCollider();
            if (collider is Node hitNode)
            {
                _currentTarget = FindInteractable(hitNode);
            }
        }

        UpdatePromptText();
    }

    private void UpdatePromptText()
    {
        if (Hud == null) return;

        if (_currentTarget != null)
        {
            Hud.ShowPrompt(_currentTarget.GetPromptText());
        }
        else
        {
            Hud.HidePrompt();
        }
    }

    private static IInteractable FindInteractable(Node node)
    {
        Node current = node;
        while (current != null)
        {
            if (current is IInteractable interactable)
            {
                return interactable;
            }
            current = current.GetParent();
        }
        return null;
    }

    private static bool IsInteractPressed()
    {
        if (InputMap.HasAction("interact"))
        {
            return Input.IsActionJustPressed("interact");
        }
        return false;
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        // Fallback tombol E jika action "interact" belum ditambahkan ke InputMap
        if (!InputMap.HasAction("interact")
            && _currentTarget != null
            && @event is InputEventKey keyEvent
            && keyEvent.Pressed
            && !keyEvent.Echo
            && keyEvent.PhysicalKeycode == Key.E)
        {
            _currentTarget.Interact(PlayerNode);
            UpdatePromptText();
        }
    }
}
