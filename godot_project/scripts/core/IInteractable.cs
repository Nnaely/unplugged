using Godot;

/// <summary>
/// Kontrak standar untuk semua objek yang bisa diinteraksi dengan tombol E
/// di seluruh level UNPLUGGED (Level 1, Level 2, dan Level 3).
/// </summary>
public interface IInteractable
{
    /// <summary>
    /// Teks petunjuk yang tampil di HUD saat pemain membidik objek ini.
    /// Contoh: "Tekan E untuk menarik tuas"
    /// </summary>
    string GetPromptText();

    /// <summary>
    /// Aksi yang dijalankan saat pemain menekan tombol E.
    /// </summary>
    void Interact(Node3D interactor);
}
