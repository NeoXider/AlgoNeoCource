using TMPro;
using UnityEngine;

namespace Lessons.M5.Y3
{
    public class DefenceUI : MonoBehaviour
    {
        public TMP_Text wallText;
        public GameObject gameOverPanel;

        // Вызывается один раз при старте сцены
        void Start()
        {
            gameOverPanel.SetActive(false);
        }

        // Показывает прочность стены
        public void ShowWallHealth(int health)
        {
            wallText.text = "Стена: " + health;
        }

        // Показывает панель проигрыша
        public void ShowGameOver()
        {
            gameOverPanel.SetActive(true);
        }
    }
}
