using Godot;

/// <summary>
/// Mengatur tampilan HUD saat bermain:
/// - Crosshair di tengah layar
/// - Prompt interaksi ("Tekan E untuk ...")
/// - Teks objektif saat ini
/// - Pesan notifikasi sementara (mis. urutan tuas salah / pintu terbuka)
/// </summary>
public partial class HudController : CanvasLayer
{
    [Export] public Label PromptLabel { get; set; }
    [Export] public Label ObjectiveLabel { get; set; }
    [Export] public Label MessageLabel { get; set; }
    [Export] public Control Crosshair { get; set; }

    private double _messageTimer = 0.0;

    public override void _Ready()
    {
        HidePrompt();

        if (MessageLabel != null)
        {
            MessageLabel.Text = "";
            MessageLabel.Visible = false;
        }
    }

    public override void _Process(double delta)
    {
        if (_messageTimer > 0.0)
        {
            _messageTimer -= delta;
            if (_messageTimer <= 0.0 && MessageLabel != null)
            {
                MessageLabel.Visible = false;
            }
        }
    }

    public void ShowPrompt(string text)
    {
        if (PromptLabel == null) return;

        PromptLabel.Text = text;
        PromptLabel.Visible = !string.IsNullOrWhiteSpace(text);
    }

    public void HidePrompt()
    {
        if (PromptLabel == null) return;

        PromptLabel.Text = "";
        PromptLabel.Visible = false;
    }

    public void SetObjective(string text)
    {
        if (ObjectiveLabel == null) return;

        ObjectiveLabel.Text = text;
        ObjectiveLabel.Visible = !string.IsNullOrWhiteSpace(text);
    }

    public void ShowMessage(string text, double duration = 2.5)
    {
        if (MessageLabel == null) return;

        MessageLabel.Text = text;
        MessageLabel.Visible = true;
        _messageTimer = duration;
    }
}
